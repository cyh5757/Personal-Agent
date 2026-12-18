"""Execute the real agent graphs without an API. The mock supplies only provider replies."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
from uuid import uuid4

from nexus_resume import wiki
from nexus_resume.research_protocol import digest
from test_wiki import index_fixture, TOPIC


@skipUnless(find_spec("deepagents"),"requires deepagents")
class StudyWorkflow(TestCase):
    def test_independent_challenge_triggers_one_recheck_and_preserves_disagreement(self):
        from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
        from langchain_core.messages import AIMessage

        class Offline(FakeMessagesListChatModel):
            def bind_tools(self,tools,**options):
                return self

        def tool(name,**args):
            return AIMessage(content="",tool_calls=[dict(name=name,args=args,id=uuid4().hex)])

        def final(**args):
            return AIMessage(content=json.dumps(args))

        def plan(status):
            return tool("write_todos",todos=[dict(content="논문별 근거 검토",status=status)])

        papers = [dict(id="item1",linked_work="W101"),dict(id="item2",linked_work="W103")]
        def original(uid, *, online):
            return dict(id=uid, author="Researcher", title="Work "+uid, year=2020, url="https://example.org",
                        sha256=digest(uid), source="test", paragraphs=["Does shame motivate change?",
                        "윤리적 실천을 위한 성찰이 출발점이다.", "사랑의 대상과 범위를 다시 묻는다."])
        def reading():
            return final(method="문헌 독해",thesis="성찰의 의미",limit="해석의 차이",unit1=2,unit2=3,
                         anchor1="윤리적 실천을 위한 성찰이",anchor2="사랑의 대상과 범위를 다시",
                         claim1="실천과 성찰",claim2="사랑의 대상")
        model = Offline(responses=[
            plan("in_progress"),tool("find_texts",query="ethics"),
            tool("analyze_article",paper_id="item1"),reading(),
            tool("analyze_article",paper_id="item2"),reading(),
            tool("compare",shared="성찰에서 실천으로 이어지는 논지",difference="사랑의 범위를 다르게 이해한다",
                 interpretation="다른 층위의 해석을 제시한다",counterreading="사랑의 범위를 확정하기 어렵다"),
            plan("completed"),final(finding="발견",limitation="한계",next_test="확장할 질문"),
            tool("inspect_passages"),tool("inspect_logic"),final(accepted=False,reason="근거 보완",challenge="맥락 확인"),
            tool("inspect_context"),tool("inspect_dispute"),final(accepted=False,reason="판단 유보",challenge="추가 비교 필요")])
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()), \
                patch("nexus_resume.wiki.discover",return_value=index_fixture()), \
                patch("nexus_resume.wiki_agents.sources",return_value=papers), \
                patch("nexus_resume.wiki_agents.fetch",original),patch("nexus_resume.wiki_read.fetch",original), \
                patch("nexus_resume.wiki_followup.fetch",original):
            folder = Path(tmp)/"wiki"
            s = wiki.build_pair("W101",TOPIC,folder,online=True,model=model)
            self.assertEqual(wiki.verify(folder,originals=True),"contested")
            self.assertEqual([r["node"] for r in s["trace"]][-3:],["challenge","recheck","publish"])
            self.assertEqual(s["followup"]["previous"]["challenge"],"맥락 확인")
            self.assertEqual(s["review"]["challenge"],"추가 비교 필요")
            self.assertEqual(s["human_review"],"pending")
