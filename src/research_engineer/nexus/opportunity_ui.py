import json
from pathlib import Path
from uuid import uuid4

import streamlit as st

from .notebook_agent import openai_model
from .opportunity import Intent, OpportunityMemory


LABELS = {
    "dormant": "보류", "active": "진행 중", "discarded": "폐기",
    "candidate": "제약 해소 가능성", "working": "검토 중", "ready": "사용자 검토 대기",
    "challenged": "반대 근거 확인 필요", "accepted": "진행 선택", "held": "보류 선택",
    "rejected": "이번 기회 거절", "withdrawn": "근거 변경으로 철회",
    "observe": "제약 미해결 · 관찰", "silent": "개입하지 않음", "duplicate": "중복 자료 · 침묵",
    "may_remove": "제약 해소 가능성 발견", "blocked": "이용 제약 확인",
    "confirm_intent": "사용자 의도 확인 필요", "withdrawn_on_correction": "자료 정정 · 제안 철회",
    "model_review": "발견 및 독립 검토", "intent_saved": "의도 변경 기록",
}


def render_opportunity_home(database: Path, fixture: Path, api_key: str | None, *, editable: bool) -> None:
    demo = json.loads(fixture.read_text(encoding="utf-8"))
    demo_id = st.session_state.get("v5_demo_id")
    if not editable and demo_id:
        database = database.with_name(f"intent-v5-{demo_id}.sqlite3")
    memory = OpportunityMemory(database)
    if not editable:
        memory.seed(demo["intents"])
    st.markdown("""
        <section class="nexus-project">
          <div><p class="nexus-project-mode">Intellectual Partner</p><h2>다시 검토할 가치가 있는 생각</h2>
          <p class="nexus-project-goal">보류한 이유를 기억하고, 새 자료가 그 조건을 바꾸는지 확인합니다.</p></div>
        </section>
        """, unsafe_allow_html=True)
    discoveries, memory_column = st.columns([1.65, 1], gap="large")
    with discoveries:
        st.subheader("새 자료 접수")
        events = {event["id"]: event for event in demo["events"]}
        current = st.selectbox("재생할 자료", list(events), format_func=lambda key: events[key]["title"])
        selected = events[current]
        st.caption(f"{selected['source']} · 시연용 합성 자료")
        if st.button("자료 접수", type="primary"):
            try:
                found = memory.receive(selected)
            except ValueError as error:
                st.error(str(error))
            else:
                if api_key and found:
                    with st.spinner("보류 이유와 자료의 반대 근거를 검토하고 있습니다."):
                        for item in found:
                            try:
                                memory.prepare(openai_model(api_key), item["event_id"], item["intent_id"])
                            except ValueError:
                                continue
                st.rerun()
        st.subheader("새로운 가능성")
        opportunities = memory.opportunities()
        if not opportunities:
            st.write("보류된 아이디어의 조건이 달라지면 여기에 표시됩니다.")
        for item in opportunities:
            _opportunity(memory, item, api_key)
    with memory_column:
        st.subheader("나의 생각")
        if editable and st.button("샘플 의도 불러오기"):
            memory.seed(demo["intents"])
            st.rerun()
        for intent in memory.intents():
            with st.expander(intent.title, expanded=intent.state == "dormant"):
                st.caption(LABELS[intent.state])
                st.text(intent.original)
                if editable and intent.state != "discarded":
                    if st.button("의도 폐기", key=f"discard-{intent.id}"):
                        memory.save_intent(Intent(**{**vars(intent), "state": "discarded"}))
                        st.rerun()
        if editable:
            with st.expander("보류된 연구 기록"):
                with st.form("save-v5-intent", clear_on_submit=True):
                    title = st.text_input("아이디어")
                    original = st.text_area("원래 생각과 보류한 이유")
                    shareable = st.checkbox("이 기록을 OpenAI 조사에 사용하는 데 동의")
                    st.caption("이 초안은 공개 현미경 분할 데이터가 필요한 연구 의도를 다룹니다.")
                    if st.form_submit_button("의도 저장"):
                        try:
                            memory.save_intent(Intent(str(uuid4()), title, original, "microscopy",
                                                      "public_paired_data", "dormant", "explicit", shareable))
                        except ValueError as error:
                            st.error(str(error))
                        else:
                            st.rerun()
        ledger = memory.ledger()
        if ledger:
            st.subheader("판단 기록")
            for entry in ledger[:8]:
                with st.expander(LABELS.get(entry["action"], entry["action"])):
                    st.json(entry, expanded=False)
            export = {"records": ledger, "opportunities": memory.opportunities()}
            st.download_button("판단 기록 내려받기", json.dumps(export, ensure_ascii=False, indent=2),
                               "nexus-v5-opportunities.json", mime="application/json")
            if not editable and st.button("가능성 시연 다시 시작", type="tertiary"):
                st.session_state["v5_demo_id"] = str(uuid4())
                st.rerun()


def _opportunity(memory, item, api_key):
    event_id, intent_id = item["event_id"], item["intent_id"]
    key = f"{event_id}-{intent_id}"
    with st.container(border=True):
        st.text(item["intent"]["title"])
        st.caption(LABELS[item["state"]])
        st.text(item["event"]["title"])
        with st.expander("보류 이유와 새 근거"):
            st.text(item["intent"]["original"])
            for evidence in item["event"]["evidence"]:
                st.text(evidence["text"])
        if item["state"] in {"candidate", "working"}:
            st.caption("자료 목록과 이용 조건이 도착했습니다. 실제 자료 검증과 연구 재개는 검토 대상입니다.")
            if api_key and item["intent"]["shareable"]:
                if st.button("Deep Agents로 독립 검토", key=f"prepare-{key}"):
                    with st.spinner("제안을 만들고 별도로 반대 근거를 확인하고 있습니다."):
                        memory.prepare(openai_model(api_key), event_id, intent_id)
                    st.rerun()
            elif not api_key:
                st.caption("Deep Agents 연결 후 가설과 반대 근거를 검토할 수 있습니다.")
        report = item["report"]
        if not report or "proposal" not in report:
            if report and "error_type" in report:
                st.warning("근거 검토를 완료하지 못했습니다. 판단 기록을 확인하세요.")
            return
        proposal, critique = report["proposal"], report["critique"]
        st.markdown("**검증 가설**")
        st.text(proposal["hypothesis"])
        st.markdown("**다음 실험과 판정 기준**")
        st.text(proposal["minimal_test"])
        st.text(proposal["success_criterion"])
        st.markdown("**독립 검토에서 남긴 이견**")
        st.text(critique["objection"])
        st.text(critique["question_to_resolve"])
        if item["state"] in {"ready", "challenged"}:
            with st.form(f"review-{key}"):
                choices = ["held", "rejected"]
                if item["state"] == "ready":
                    choices.insert(0, "accepted")
                choice = st.selectbox("검토 결정", choices, format_func=LABELS.__getitem__)
                reason = st.text_input("결정 이유")
                if st.form_submit_button("결정 저장"):
                    memory.review(event_id, intent_id, choice, reason)
                    st.rerun()
        if item["state"] == "accepted":
            plan = (
                f"# {item['intent']['title']}\n\n{proposal['hypothesis']}\n\n"
                f"## 최소 실험\n\n{proposal['minimal_test']}\n\n"
                f"## 판정 기준\n\n{proposal['success_criterion']}\n\n"
                f"## 남은 제약과 반대 근거\n\n{proposal['remaining_constraint']}\n"
                f"{critique['objection']}\n\n## 근거 ID\n\n"
                + "\n".join(f"- {note_id}" for note_id in dict.fromkeys(proposal["citations"] + critique["citations"]))
            )
            st.download_button("검증 계획 저장", plan, "nexus-v5-plan.md", mime="text/markdown", key=f"export-{key}")
