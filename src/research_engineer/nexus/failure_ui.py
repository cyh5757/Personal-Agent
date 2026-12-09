import json
from pathlib import Path

import streamlit as st

from .failure_triage import FailureInbox, compare_runs, dossier
from .notebook_agent import openai_model


ATTRIBUTION = {
    "evaluation": "평가 과정부터 확인",
    "model": "모델 변경부터 확인",
    "undetermined": "추가 근거가 필요",
}


def render_failure_triage(database: Path, fixture: Path, api_key: str | None) -> None:
    project = json.loads(fixture.read_text(encoding="utf-8"))
    inbox = FailureInbox(database)
    cases = {item["id"]: item for item in project["cases"]}
    st.header(project["project"])
    st.write(project["goal"])
    selected = st.selectbox("접수할 실험 결과", list(cases), format_func=lambda key: cases[key]["title"])
    case = cases[selected]
    entry = inbox.get(selected)
    left, right = st.columns([1.65, 1], gap="large")
    with left:
        st.subheader("실험 결과")
        st.write(case["event"])
        st.dataframe(compare_runs(case), hide_index=True, width="stretch")
        st.caption(project["cohort"])
        if entry is None:
            budget = st.number_input("GPU 조사 예산 (분)", min_value=0, value=20)
            if st.button("실험 결과 접수", type="primary"):
                accepted = inbox.receive(selected, budget)
                if accepted and api_key:
                    with st.spinner("대조 실험, 변경 내역, 과거 실패를 확인하고 있습니다."):
                        inbox.prepare(openai_model(api_key), project, case)
                st.rerun()
        else:
            _render_plan(inbox, project, case, entry, api_key)
    with right:
        st.subheader("근거 자료")
        for note in dossier(project, case).values():
            with st.expander(note.title):
                st.text(note.body)
        if entry:
            with st.expander("실행 기록"):
                st.json(entry, expanded=False)
            st.download_button("실행 기록 저장", json.dumps(entry, ensure_ascii=False, indent=2),
                               f"{selected}-investigation.json", mime="application/json")


def _render_plan(inbox, project, case, entry, api_key):
    with st.container(key="failure-next-action", border=True):
        st.subheader("조사 계획")
        state = entry["state"]
        st.caption(f"GPU 예산 {entry['budget']}분 · 중복 수신 {entry['deliveries'] - 1}건")
        if state in {"waiting", "failed", "working"}:
            if state == "failed":
                st.warning("검증 가능한 브리핑을 만들지 못했습니다. 실행 기록을 확인하세요.")
            elif state == "working":
                st.write("조사 결과를 기다리고 있습니다.")
            else:
                st.write("실험 결과를 접수했습니다.")
            if api_key:
                if st.button("실험 조사 시작", type="primary"):
                    with st.spinner("대조 실험, 변경 내역, 과거 실패를 확인하고 있습니다."):
                        inbox.prepare(openai_model(api_key), project, case)
                    st.rerun()
            else:
                st.caption("조사를 실행하려면 왼쪽의 Deep Agents 연결에 API 키를 입력하세요.")
        else:
            report = entry["report"]
            st.markdown(f"**{ATTRIBUTION[report['attribution']]}**")
            st.text(report["finding"])
            st.markdown("**다른 가능성**")
            st.text(report["alternative"])
            st.markdown(f"**다음 확인 · GPU {report['gpu_minutes']}분**")
            st.text(report["next_check"])
            st.markdown("**판정 기준**")
            st.text(report["acceptance_criterion"])
            if state == "prepared":
                yes, no = st.columns(2)
                approve = yes.button("실험 조사 계획 확정", type="primary", width="stretch")
                reject = no.button("실험 조사 계획 거절", width="stretch")
                if approve or reject:
                    inbox.review(case["id"], approve=approve)
                    st.rerun()
            elif state == "approved":
                st.success("조사 계획을 확정했습니다.")
                plan = (
                    f"# {case['title']}\n\n{report['finding']}\n\n"
                    f"## 다음 확인\n\n{report['next_check']}\n\n"
                    f"## 판정 기준\n\n{report['acceptance_criterion']}\n"
                )
                st.download_button("실험 조사 계획 저장", plan, f"{case['id']}.md", mime="text/markdown")
            else:
                st.info("이 계획은 거절했습니다.")
        if st.button("같은 실험 결과 다시 보내기", type="tertiary"):
            inbox.receive(case["id"], entry["budget"])
            st.rerun()
