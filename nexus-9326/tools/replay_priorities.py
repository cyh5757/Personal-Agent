"""Replay a published, paid assessment against local controls in an isolated installation."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from unittest.mock import patch

from nexus_resume import wiki_web as web


def replay(root):
    report=web.read(root/"evidence/fit.json")
    base=web.read(root/"step2/study.json")
    root_id=base["graph"]["seed"]
    work=report["linked_work"]
    with TemporaryDirectory() as d, patch.object(web,"paid",side_effect=AssertionError("Unexpected provider")) as paid, \
            patch("nexus_resume.wiki_fit.assess",side_effect=AssertionError("Unexpected model")) as model:
        studio=web.Studio(Path(d))
        studio.archive=Path(d)/"replay"
        studio.state.update(status="done",run="replay",nodes=[dict(id=root_id)],fits=[report])
        answers=[]
        for goal in ["번역 성능","학습 병렬성","학습 병렬성","번역 성능"]:
            data=studio.profile(dict(action="profile",goal=goal,direct=False))
            answers.append(data["items"][0])
        assert [v["state"] for v in answers]==["review","hold","hold","review"]
        assert not answers[2]["changed"] and not answers[2]["notify"]
        doc=dict(linked_work=work,title=report["title"])
        controls=[]
        for action in ("reject","reopen","resolve","reopen"):
            item=studio.profile(dict(action=action,work=work,run="replay"))["items"][0]
            if action!="reopen":
                assert not studio._review_candidate(None,base,doc,b"",lambda *_:None)
            controls.append(dict(action=action,state=item["state"],excluded=studio.desk.excluded(root_id)))
        assert [c["state"] for c in controls]==["reject","review","resolve","review"]
        return dict(input="evidence/fit.json",source="기존 공개 원문 대조 결과와 로컬 정책 재생",
                    note="자동 편입 직전의 차단과 재검토 상태를 검사합니다. 재개방 후 실제 위키 편입은 실행하지 않습니다.",
                    pdf=report["pdf_sha256"],sources=report["sources"],answers=answers,controls=controls,
                    provider_entries=paid.call_count,assessments=model.call_count,events=studio.desk.data["events"])


if __name__=="__main__":
    print(json.dumps(replay(Path.cwd()),ensure_ascii=False,indent=2))
