"""Read-only, optional Google Drive import. Browser session secrets expire in RAM."""
import base64
import hashlib
import json
import re
import secrets
import threading
import time
from urllib.parse import urlencode, urlsplit, parse_qs
import urllib.request
import certifi
import ssl

LIMIT = 16 * 1024 * 1024
SCOPE = "https://www.googleapis.com/auth/drive.readonly"
API = "https://www.googleapis.com/drive/v3/files"
ID = re.compile(r"[A-Za-z0-9_-]{10,160}")


class DriveError(ValueError):
    pass


def shared_id(link):
    if not isinstance(link,str):
        raise DriveError("공개 Drive 링크를 입력하세요.")
    u = urlsplit(link.strip())
    if u.scheme != "https" or u.netloc != "drive.google.com":
        raise DriveError("drive.google.com의 PDF 공유 링크를 사용하세요.")
    m = re.fullmatch(r"/file/d/([A-Za-z0-9_-]+)(?:/(?:view|preview|edit))?/?",u.path)
    q = parse_qs(u.query)
    key = q.get("resourcekey", [""])[0]
    uid = m[1] if m else q.get("id",[""])[0] if u.path in ("/open","/uc") else ""
    if not ID.fullmatch(uid) or (key and not ID.fullmatch(key)):
        raise DriveError("폴더나 문서 링크 대신 PDF 한 편의 공유 링크를 사용하세요.")
    return uid, key


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _request(url, *, token=None, form=None, pdf=False):
    headers = {"Authorization":"Bearer "+token} if token else {}
    req = urllib.request.Request(url, data=urlencode(form).encode() if form else None, headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect, urllib.request.HTTPSHandler(
        context=ssl.create_default_context(cafile=certifi.where())))
    try:
        with opener.open(req,timeout=20) as src:
            size = LIMIT if pdf else 256*1024
            body = src.read(size+1)
        if len(body)>size:
            raise DriveError("응답이 큽니다. 16 MiB 이하의 PDF를 선택하세요.")
        if not pdf:
            return json.loads(body)
        if body.startswith(b"%PDF-"):
            return body
    except DriveError:
        raise
    except (OSError, ValueError):
        pass
    raise DriveError("Drive가 요청을 처리하지 못했습니다. 액세스 권한, Drive API 설정과 파일 형식을 확인하세요.")


class Drive:
    def __init__(self):
        self.lock = threading.Lock()
        self.pending = {}
        self.accounts = {}

    def purge(self):
        for sessions in (self.pending,self.accounts):
            for k,row in list(sessions.items()):
                if row["expires"]<=time.monotonic():
                    sessions.pop(k)

    def callback(self, params):
        with self.lock:
            self.purge()
            ref = self.pending.pop(params.get("state",[""])[0],None)
            if not ref or not params.get("code"):
                return False
            result = _request("https://oauth2.googleapis.com/token",form=dict(
                code=params["code"][0],client_id=ref["id"],client_secret=ref["secret"],
                redirect_uri=ref["redirect"],grant_type="authorization_code",code_verifier=ref["verifier"]))
            if not result.get("access_token") or SCOPE not in result.get("scope",SCOPE).split():
                return False
            self.accounts[ref["tab"]] = dict(token=result["access_token"],
                expires=time.monotonic()+min(3500,int(result.get("expires_in",3500))),files={})
            return True

    def action(self, tab, host, data):
        if (not re.fullmatch("[0-9a-f]{64}",tab) or not isinstance(data,dict)
                or not re.fullmatch(r"127\.0\.0\.1:\d{1,5}",host)):
            raise DriveError("현재 탭을 새로 고쳐 주세요.")
        op=data.get("op")
        with self.lock:
            self.purge()
            if op in ("connect","disconnect"):
                self.accounts.pop(tab,None)
                self.pending={k:v for k,v in self.pending.items() if v["tab"]!=tab}
            if op=="connect":
                conf=data.get("installed")
                if not isinstance(conf,dict) or not re.fullmatch(r"[\w.-]+\.apps\.googleusercontent\.com",str(conf.get("client_id",""))) or not isinstance(conf.get("client_secret"),str) or not 4<=len(conf["client_secret"])<=256:
                    raise DriveError("Google Cloud에서 내려받은 데스크톱 앱 OAuth JSON을 선택하세요.")
                state, verifier=secrets.token_urlsafe(32),secrets.token_urlsafe(48)
                redirect="http://"+host+"/google/callback"
                self.pending[state]=dict(expires=time.monotonic()+300,tab=tab,id=conf["client_id"],
                    secret=conf["client_secret"],verifier=verifier,redirect=redirect)
                challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().strip("=")
                return dict(url="https://accounts.google.com/o/oauth2/v2/auth?"+urlencode(dict(
                    client_id=conf["client_id"],state=state,response_type="code",scope=SCOPE,
                    redirect_uri=redirect,access_type="online",code_challenge=challenge,
                    code_challenge_method="S256",prompt="select_account consent")))
            account=self.accounts.get(tab)
            if op in ("status","disconnect"):
                return dict(connected=bool(account))
        if op=="shared":
            uid,key=shared_id(data.get("url"))
            query=dict(id=uid,export="download")
            if key:
                query["resourcekey"]=key
            return _request("https://drive.usercontent.google.com/download?"+urlencode(query),pdf=True)
        if not account:
            raise DriveError("Google Drive 연결이 필요합니다.")
        if op=="list":
            term=str(data.get("q","")).strip()[:160].replace("\\","\\\\").replace("'","\\'")
            q="trashed = false and mimeType = 'application/pdf'"
            if term:
                q+=" and name contains '"+term+"'"
            result=_request(API+"?"+urlencode(dict(q=q,pageSize=30,orderBy="modifiedTime desc",
                fields="files(id,name,size,capabilities/canDownload)")),token=account["token"])
            files=[dict(id=f["id"],name=f["name"][:250],size=int(f["size"])) for f in result.get("files",[])
                   if ID.fullmatch(f["id"]) and 0<int(f.get("size",0))<=LIMIT and f.get("capabilities",{}).get("canDownload")]
            account["files"]={r["id"]:r["name"] for r in files}
            return dict(files=files)
        uid=data.get("id")
        if op=="get" and isinstance(uid,str) and uid in account["files"]:
            return _request(API+"/"+uid+"?alt=media&supportsAllDrives=true",token=account["token"],pdf=True)
        raise DriveError("목록에서 PDF를 다시 선택하세요.")
