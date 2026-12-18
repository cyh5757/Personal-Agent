"""Optional local previews of figure/table regions, isolated from the server and model."""
from hashlib import sha256
from importlib.util import find_spec
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from .research_protocol import digest, read, save
from .wiki_pdf import _local

_RENDER = r"""
import base64, json, re, struct, sys, zlib
sys.path.insert(0,sys.argv[1])
import pypdfium2 as pdfium
pdf=pdfium.PdfDocument(sys.stdin.buffer.read())
if not 1<=len(pdf)<=100:sys.exit(1)
def png(bitmap):
    def pack(v):return struct.pack('>I',v)
    def section(tag,body):return pack(len(body))+tag+body+pack(zlib.crc32(tag+body))
    w,h=bitmap.width,bitmap.height
    assert 0<w<=1200 and 0<h<=1200 and bitmap.format==2
    pixels=bytes(bitmap.buffer)
    raw=bytearray()
    for i in range(h):
        off=i*bitmap.stride
        row=bytearray(pixels[off:off+3*w])
        row[::3],row[2::3]=row[2::3],row[::3]
        raw.append(0)
        raw.extend(row)
    return (b'\x89PNG\r\n\x1a\n'+section(b'IHDR',pack(w)+pack(h)+bytes([8,2,0,0,0]))
            +section(b'IDAT',zlib.compress(raw,5))+section(b'IEND',b''))
items=[]
for i in range(1,min(36,len(pdf))):
    page=pdf[i]
    width,height=page.get_size()
    if not (250<=width<=1400 and 250<=height<=1600):continue
    tp=page.get_textpage()
    text=tp.get_text_range()
    if '@' in text or re.search(r'(?i)sk-|password|private key|token\s*[:=]|file://',text):continue
    for match in re.finditer(r'(?im)^(Figure|Table|Fig\.|그림|표)\s*(\d+)\s*[:.|]',text):
        table=match[1].casefold() in ('table','표')
        if sum(row['table']==table for row in items)>=2:continue
        search=tp.search(match[0].strip())
        hit=search.get_next()
        if not hit:continue
        y=tp.get_charbox(hit[0])[1]
        # Most figures are captioned below, most tables above. Label as a preview, not a full extraction.
        top=min(height-8, y+(50 if table else height*.48))
        bottom=max(10, y-(height*.42 if table else 65))
        if top<=bottom:continue
        image=page.render(scale=1024/width,crop=(width*.068,bottom,width*.068,height-top))
        data=png(image)
        if len(data)>550000:continue
        items.append(dict(page=i+1, label=('표 ' if table else '그림 ')+match[2],table=table,
                          image=base64.b64encode(data).decode('ascii')))
        break
    if len(items)>=4:break
print(json.dumps(items))
"""


def prepare(raw, local):
    """Only for an inspected public upload. Never store the PDF itself."""
    try:
        uid = sha256(raw).hexdigest()
        path = _local(local/"wiki-figures"/(uid+".json"))
        spec = find_spec("pypdfium2")
        if path.exists() or not spec or not spec.origin:
            return
        env = {k:os.environ[k] for k in ("SYSTEMROOT","WINDIR") if k in os.environ}
        result = subprocess.run([sys.executable,"-I","-B","-c",_RENDER,str(Path(spec.origin).parent.parent)],
                                input=raw,capture_output=True,timeout=15,env=env)
        if not result.returncode:
            rows = json.loads(result.stdout)
            path.parent.mkdir(exist_ok=True)
            save(path,dict(uid=uid, rows=rows, sha256=digest(rows)))
    except (OSError,ValueError,subprocess.TimeoutExpired):
        pass


def previews(study, local):
    out = {}
    for n in study["readings"]:
        uid = n["sha256"]
        if not re.fullmatch("[a-f0-9]{64}",uid):
            continue
        try:
            path = _local(local/"wiki-figures"/(uid+".json"))
            if not path.is_file() or path.stat().st_size > 3_200_000:
                continue
            saved=read(path)
            if saved["uid"]==uid and digest(saved["rows"])==saved["sha256"]:
                out[n["linked_work"]]=saved["rows"]
        except (OSError,ValueError,TypeError,KeyError):
            continue
    return out
