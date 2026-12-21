"""Markdown memory. Disagreements and unanswered questions remain addressable."""
from pathlib import Path
import json
import re

from .knowledge_wiki import wiki_lint
from .research_protocol import require


def plain(text):
    # No embedded links, markup or forged frontmatter from untrusted sources.
    return " ".join(str(text).split()).translate(str.maketrans("[]<>","［］＜＞"))


def make_pages(study):
    graph = study["graph"]
    files, index = {}, []
    slugs = {n["id"]:"work-"+n["id"].lower() for n in graph["nodes"]}

    def page(category, slug, title, content):
        path = (category + "/" if category else "") + slug + ".md"
        require(path not in files and re.fullmatch("[a-z0-9-]+",slug), "Ambiguous wiki page")
        title = plain(title)
        description = json.dumps(title,ensure_ascii=False) if study.get("version",1)>=2 else title
        files[path] = f"---\nname: {slug}\ndescription: {description}\n---\n\n# {title}\n\n{content.strip()}\n"
        index.append(f"- [[{slug}]] — {title}")

    notes = study["readings"]
    multi=study.get("version",1)>=3
    dense=study.get("version")==4
    if multi:
        from .wiki_logic import KINDS
        if dense:
            from .wiki_connections import TYPES as KINDS
        works={n["linked_work"]:(i,n) for i,n in enumerate(notes,1)}
        links={k:[] for k in slugs}
        listing=[]
        from .wiki_attribution import displayed,LABELS
        for i,original in enumerate(study["relations"],1):
            edge=displayed(original)
            a,b=edge["source"],edge["target"]
            status="검토 동의" if edge["accepted"] else "판단 유보"
            kind=LABELS[edge["kind"]] if edge is not original else KINDS[edge["kind"]]
            slug=f"relation-{i}"
            left,right=works[a][0],works[b][0]
            listing.append(f"- [[{slug}]] · {status} · [[reading-{left}]] → {kind} → [[reading-{right}]]")
            links[a].append(f"- [[{slug}]] · {status} · {kind} → [[{slugs[b]}]]")
            links[b].append(f"- [[{slug}]] · {status} · {kind} ← [[{slugs[a]}]]")
            sections=[plain(edge["rationale"])]
            if dense:
                sections.insert(0,"비교 대상으로 고른 이유 · "+plain(edge["basis"]))
            guard=edge.get("claim_check")
            if guard and guard["checks"]:
                lines=["## 지표별 원문 대조"]
                for item in guard["checks"]:
                    state="유보" if item["state"]=="hold" else "대조"
                    lines.append(f"- {plain(item['label'])} · {state} · {plain(item['reason'])}")
                sections.append("\n".join(lines))
            for uid,key,label in [(a,"source_point","논증을 제시한 글"),(b,"target_point","비교 대상")]:
                j,note=works[uid]
                point=(edge["expanded_points"][key.split("_")[0]] if "expanded_points" in edge else note["points"][edge[key]])
                sections.append(f"## {label} · [[reading-{j}]]\n{plain(note['title'])}\n\n"
                                f"{plain(point['claim'])}\n\n{point['label']} · {point['url']}")
            if edge is not original:
                sections.append("## 발화 주체 확인 전의 해석 · "+KINDS[original["kind"]]+"\n"+plain(original["rationale"])+"\n\n"+plain(original["review"]))
            if "previous" in edge:
                prior=edge["previous"]
                sections.append("## 최초 제안과 이견 · "+KINDS[prior["kind"]]+"\n"+plain(prior["rationale"])+
                                "\n\n"+plain(prior["review"]))
            if edge is not original and study.get("display_revision"):
                scope=("해당 논문의 실험 전제나 추론에 대한 이의입니다. 관측 결과가 틀렸다고 결론 내리려면 별도 검증이 필요합니다."
                       if edge["kind"]=="refutes" else "선행 연구의 입장을 소개한 근거입니다. 별도의 지지 실험으로 집계하지 않습니다.")
                sections.extend(["## 검토 범위\n"+scope,"[[argument]] · [[escalations]]"])
            else:
                sections.extend(["## 독립 검토\n"+plain(edge["review"]),
                                 "## 남은 반론\n"+plain(edge["decision"]["challenge"]),
                                 "[[argument]] · [[escalations]]"])
            if study.get("prompts") and edge.get("act_audit"):
                check=edge["act_audit"]
                sections.append("## 인용 행위 대조\n"+plain(" · ".join(check["acts"]) or "발화 판정 유보")
                                +"\n\n"+plain(check["reason"])+"\n\n"+plain(check["challenge"]))
            if study.get("prompts") and edge.get("converged"):
                sections.append("## 지지 범위\n두 논문의 자체 결과가 같은 명제를 어느 범위까지 지지하는지 검토했습니다.")
            numbers={node["id"]:pos for pos,node in enumerate(graph["nodes"],1)}
            labels=f"색인 #{numbers[a]} → #{numbers[b]}" if study.get("prompts") else f"문헌 {left} → 문헌 {right}"
            page("relations",slug,f"{kind} · {status} · {labels}","\n\n".join(sections))
        page("topics","argument","논증과 반례",
             "화살표는 왼쪽 논문이 오른쪽 주장에 어떤 입장을 취하는지 나타냅니다. 검토 동의는 사용자 채택과 별개입니다.\n\n"
             +("\n".join(listing) or "두 근거를 대조한 기록이 없습니다.")+"\n\n[[exploration]]")
        steps=[f"- 제{x['number']}판 · {plain(x['route']['why'])}" for x in study["rounds"]]
        if dense:
            v=study["ontology"]
            catalog=[]
            for field,group in (("categories","category"),("concepts","concept")):
                for j,name in enumerate(v[field],1):
                    slug=group+"-"+str(j)
                    members=[i for i,n in enumerate(notes,1) if
                             (name==n["category"] if group=="category" else name in n["concepts"])]
                    refs="\n".join(f"- [[reading-{i}]] · "+plain(notes[i-1]["title"]) for i in members)
                    label=("연구 범주" if group=="category" else "공통 개념")+" · "+plain(name)
                    page("topics",slug,label,(refs or "해당하는 독해 결과가 없습니다.")+"\n\n[[ontology]]")
                    catalog.append(f"- [[{slug}]] · {label} ({len(members)}편)")
            page("topics","ontology","연구 범주와 개념",plain(v["question"])+"\n\n"+"\n".join(catalog)+"\n\n[[exploration]]")
            steps.extend(["[[ontology]]"]+[f"- {x['label']} · {x['done']}/{x['total']} · {x['detail']}" for x in study["tasks"]])
        if study.get("admissions"):
            entries=[]
            for item in study["admissions"]:
                report=item["report"]
                uid=report["linked_work"]
                entries.extend([f"## [[reading-{works[uid][0]}]] · "+plain(report["title"]),
                                "승인한 근거 · "+plain(report["reason"]),
                                "활용 · "+plain(" / ".join(report["uses"])),
                                "남은 반론 · "+plain(report["challenge"]),
                                f"[[{slugs[uid]}]] · [[argument]]"])
            page("topics","admissions","사용자가 추가한 논문","\n\n".join(entries))
            steps.append("[[admissions]]")
        page("topics","exploration","탐색 이력과 남은 작업",
             plain(study["stop_reason"])+"\n\n"+"\n".join(steps)+"\n\n[[argument]] · [[next-question]]")
    summary, review = study["synthesis"], study["review"]
    if study.get("followup"):
        check = study["followup"]
        sources = [f"- {row['year']}년 {row['label']} · {row['url']}" for row in check["locators"]]
        correction = study.get("editorial",{}).get("note","")
        page("topics","recheck","최초 반론과 근거 보강",
             "## 최초 반론\n"+plain(check["previous"]["challenge"])+"\n\n## 재검토\n"+
             plain(correction or review["reason"])+"\n\n"+"\n".join(sources)+"\n\n[[argument]] · [[escalations]]")
    source_links = " · ".join(f"[[reading-{i+1}]]" for i in range(len(notes)))
    if summary:
        page("topics", "argument", "비교 논증 · "+study["topic"],
             "\n\n".join(f"## {title}\n{plain(summary[k])}\n\n근거 {source_links}"
                         for k,title in [("shared","공통 전제"),("difference","해석의 차이"),
                                          ("interpretation","잠정 해석"),("counterreading","다른 독법")]))
    ruling = study.get("editorial",{}).get("note") or review.get('reason','원문 분석 대기')
    if multi:
        issues=[line for line in listing if "판단 유보" in line]
        issues.extend(f"- [[{slugs[p['id']]}]] · {plain(p['reason'])}" for p in study["gaps"])
        issues.extend(f"- [[{slugs[p['source']]}]] → [[{slugs[p['target']]}]] · {plain(p['reason'])}"
                      for p in study["pending"])
        if graph["seed"] not in works:
            issues.append("- 기준 논문은 서지만 확인했습니다. 원문 독해를 확인한 자료만 해석에 사용하세요.")
        page("","escalations","검토가 필요한 주장",
             ("\n".join(issues) or "독자의 최종 검토를 기다립니다.")+"\n\n[[argument]] · [[exploration]]")
    else:
        page("", "escalations", "검토가 필요한 주장", f"{plain(ruling)}\n\n"
         f"{plain(review.get('challenge','원문을 확보하기 전에는 저자의 주장으로 단정하지 않습니다.'))}\n\n"
         + ("[[argument]]" if summary else "") + "\n\n" + "\n\n".join(map(plain, graph["warnings"])))
    page("open_questions","next-question","남은 연구 질문",
         plain(study.get("master",{}).get("next_test") or study.get("blocker") or study["topic"]) +
         "\n\n[[escalations]]")
    for i, note in enumerate(notes,1):
        items = [f"{plain(note['author'])} ({note['year']}) · {note['url']}",
                 "## 방법\n"+plain(note["method"]), "## 논지\n"+plain(note["thesis"])]
        if dense:
            v=study["ontology"]
            topics=[f"[[category-{v['categories'].index(note['category'])+1}]] "+plain(note["category"])]
            topics.extend(f"[[concept-{v['concepts'].index(c)+1}]] "+plain(c) for c in note["concepts"])
            items.insert(1,plain(note["edition"])+" · "+" · ".join(topics))
        for point in note["points"]:
            corrected = next((e for e in study.get("editorial",{}).get("sources",[])
                              if e["id"]==note["id"] and e.get("also_for")==point["unit"]), None)
            first = f"{corrected['label']} · " if corrected else ""
            items.append(f"## 근거 · {first}{point['label']}\n{plain(point['claim'])}\n\n{point['url']}")
        for extra in study.get("editorial",{}).get("sources",[]):
            if extra["id"] == note["id"]:
                items.append(f"## 위치 재확인 · {extra['label']}\n{plain(extra['caption'])}\n\n{extra['url']}")
        if multi:
            uid=note["linked_work"]
            items += [f"## 서지와 논증 관계\n[[{slugs[uid]}]]\n\n"+"\n".join(links[uid])]
        items += ["## 한계\n"+plain(note["limit"]), "[[argument]]" if summary or multi else "[[escalations]]"]
        page("documents",f"reading-{i}",note["title"],"\n\n".join(items))
    for node in graph["nodes"]:
        uid = node["id"]
        lines = [f"{plain(', '.join(node['authors'][:4]))} ({node.get('year') or '연도 미상'})",
                 node["url"], "출처 · "+node["metadata_url"]]
        if multi:
            lines += [f"기준 논문에서 {node['depth']}단계 · [[exploration]]",*links[uid]]
            lines += [plain(w) for w in graph["warnings"] if w.startswith(uid) or
                      (uid==graph["seed"] and not re.match(r"^W[0-9]+",w))]
        linked = [i for i,r in enumerate(notes,1) if r.get("linked_work")==uid
                  or (not r.get("linked_work") and r.get("doi") and r["doi"].lower() == node["doi"].lower())]
        if linked:
            lines.append("원문 검토 " + " ".join(f"[[reading-{i}]]" for i in linked))
        else:
            lines.append("색인 후보 · 전문을 확인하지 않아 주장의 근거로 쓰지 않았습니다.")
        for edge in graph["edges"]:
            if uid not in (edge["source"],edge["target"]):
                continue
            out = uid == edge["source"]
            relation = "관련 후보" if edge["kind"]=="related" else "참고문헌" if out else "이 글을 인용"
            other = edge["target"] if out else edge["source"]
            lines.append(f"- {relation} [[{slugs[other]}]]")
        page("entities",slugs[uid],node["title"],"\n\n".join(lines))
    files["_schema.md"] = "# 원칙\n인용은 인용한 글에서 인용된 글로 향한다. 추천과 해석은 별도 근거가 필요하다.\n"
    files["_index.md"] = "# "+plain(study["topic"])+"\n\n"+"\n".join(index)+"\n"
    problems = {k:v for k,v in wiki_lint(files).items() if v and not (multi and k=="oversized")}
    require(not problems, f"Knowledge Wiki lint: {list(problems)}")
    return files


def write_pages(folder, files):
    for name, text in files.items():
        path = folder / "wiki" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(text)


def search(folder: Path, question: str):
    """Read-only local retrieval with source paths and linked pages. Zero provider calls."""
    terms = set(re.findall(r"[^\W_]{2,}", question.lower()))
    ranked = []
    for path in (folder/"wiki").rglob("*.md"):
        if path.name.startswith("_"):
            continue
        body = path.read_text("utf8")
        matches = [line for line in body.splitlines() if any(t in line.lower() for t in terms)]
        if matches:
            ranked.append((len(matches), str(path.relative_to(folder)), matches[:3]))
    return sorted(ranked, reverse=True)[:6]
