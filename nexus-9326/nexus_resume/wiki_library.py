"""One local, portable index for verified wiki editions. No model, network or raw PDFs."""
from html import escape
from pathlib import Path
from urllib.parse import quote

from .research_protocol import read, require


def collect(root: Path):
    from .wiki import verify
    runs, works = [], {}
    for f in sorted(root.iterdir()):
        if not f.is_dir() or f.is_symlink() or not (f/"study.json").is_file() or not (f/"wiki").is_dir():
            continue
        try:
            status = verify(f)
            s = read(f/"study.json")
        except (ValueError, KeyError, OSError, TypeError):
            print(f"검증 실패로 건너뜀 · {f.name}")
            continue
        href = quote(f.name, safe="")+"/index.html"
        run = dict(topic=s["topic"], date=s["created"][:10], status=status, href=href, seed=s["graph"]["seed"])
        runs.append(run)
        for n in s["graph"]["nodes"]:
            paper = works.setdefault(n["id"],dict(title=n["title"], year=n["year"], doi=n["doi"], studies=[]))
            paper["studies"].append(run)
    return runs, works


def library(root: Path):
    runs, works = collect(root)
    require(runs, "No verified wikis in this directory")
    rows = []
    statuses = dict(metadata="색인만 확인",blocked="근거 부족",contested="검토 이견",reviewed="독립 검토 완료")
    def link(r, fragment=""):
        tag = "기준 논문 · " if fragment=="#paper:"+r["seed"] else ""
        return (f'<a href="{r["href"]}{fragment}"><small>{tag}{r["date"]} · {statuses[r["status"]]}</small>'
                f'{escape(r["topic"])}</a>')
    links = ''.join(link(r) for r in sorted(runs,key=lambda r:r["date"],reverse=True))
    for uid, w in sorted(works.items(),key=lambda it:(-len(it[1]["studies"]),it[1]["title"])):
        refs = ''.join(link(r,"#paper:"+quote(uid)) for r in w["studies"])
        rows.append(f'<article data-count="{len(w["studies"])}"><h3>{escape(w["title"])}</h3>'
                    f'<small>{w["year"] or "연도 미상"} · {escape(w["doi"] or uid)}</small>{refs}</article>')
    title = f"연구 {len(runs)}건 · 논문 {len(rows)}편"
    html = f"""<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline';base-uri 'none'">
<title>NEXUS · 나의 연구 서재</title>
<style>body{{margin:32px auto;width:min(92%,970px);background:#f3f6fa;color:#152843;font:16px/1.6 "Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}}
small{{display:block;color:#52647e}}a{{display:block;color:#304baf;text-decoration:none;margin-top:12px}}a:hover{{text-decoration:underline}}
h1,h3{{margin:0}}h2{{font-size:20px;margin-top:30px}}article,section{{border:1px solid #ccd7e6;background:white;border-radius:10px;padding:20px;margin-top:12px}}
input[type=search]{{width:100%;padding:14px;font:inherit;margin-bottom:10px;border:1px solid #abb8d1;border-radius:8px}}</style>
<small>NEXUS　/　개인 위키</small><h1>나의 연구 서재</h1><p>{title} · 같은 OpenAlex ID를 가진 논문을 묶었습니다.</p>
<section>{links}</section><h2>논문별로 다시 보기</h2>
<input type="search" aria-label="논문 검색" placeholder="제목, DOI 또는 연구 질문으로 찾기">
<label><input type="checkbox"> 여러 연구에 등장한 논문만</label>　<span role="status"></span>
{''.join(rows)}
<script>
const [q,repeat]=document.querySelectorAll('input');
function filter(){{
 let n=0;
 for(const row of document.querySelectorAll('article')){{
   row.hidden=(repeat.checked && +row.dataset.count<2)||!row.textContent.toLowerCase().includes(q.value.trim().toLowerCase());
   if(!row.hidden)n++;
 }}
 document.querySelector('[role=status]').textContent=n+'편';
}}
q.oninput=repeat.onchange=filter;filter();
</script></html>"""
    from .research_protocol import digest
    path = root/("library-"+digest(html)[:12]+".html")
    if path.exists():
        require(not path.is_symlink() and path.read_text("utf8")==html, "Library index changed")
    else:
        with path.open("x",encoding="utf8",newline="\n") as stream:
            stream.write(html)
    return path
