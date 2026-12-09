import json
from dataclasses import asdict
from pathlib import Path

import streamlit as st

from .competition import prepare_report, replay_competition
from .notebook import Notebook, ResearchProfile
from .notebook_agent import openai_model


ACTIONS = {
    "notify": "알림 제안", "prepare": "알림 보류 · 조사 준비", "record": "기록만",
    "silent": "침묵", "invalidate": "이전 조사 무효화", "observe": "관찰",
}
REASONS = {
    "violated": "목표를 넘는 새 관측",
    "met": "현재 목표 충족",
    "focus_mode": "집중 시간에는 비긴급 알림 보류",
    "duplicate_event": "이미 처리한 관측",
    "corrected_observation": "정정에 따라 이전 근거 변경",
}
SCENARIOS = {
    "standard": "일반 시간", "focus": "집중 시간", "relaxed": "완화된 목표", "personal": "내 설정",
}


def render_competition(notebook: Notebook, fixture: Path, api_key: str | None) -> None:
    st.header("같은 관측, 다른 판단")
    st.write("택배 라벨 검사 연구원의 지연시간 목표와 집중 여부를 바꿔 160ms 관측을 재생합니다.")
    saved = notebook.profile()
    with st.form("competition-profile"):
        goal = st.number_input("내 지연시간 목표 (ms)", min_value=1, value=saved.target_ms)
        focus = st.checkbox("집중 시간에는 비긴급 알림 보류", value=saved.focus_mode)
        prepare = st.checkbox("재생 중 필요한 조사 브리핑도 실행", disabled=not api_key)
        replay = st.form_submit_button("프로필 저장 및 사례 재생", type="primary")
        if replay:
            profile = ResearchProfile(goal, focus)
            notebook.save_profile(profile)
            st.session_state.competition_replay = replay_competition(fixture, profile)

    if "competition_replay" not in st.session_state:
        return
    rows, notes = st.session_state.competition_replay
    standard, duplicate, correction, focused, relaxed, personal = rows
    for column, entry in zip(st.columns(3), (standard, focused, relaxed), strict=True):
        with column:
            st.markdown(f"**{SCENARIOS[entry['scenario']]} · {entry['profile']['target_ms']}ms**")
            st.write(ACTIONS[entry["action"]])
            st.caption(REASONS[entry["reason"]])

    st.subheader("내 설정의 결과")
    st.write(
        f"**{ACTIONS[personal['action']]}** · 목표 {personal['profile']['target_ms']}ms · "
        f"관측 {personal['event']['latency_ms']}ms"
    )
    st.caption(f"중복 재생 → {ACTIONS[duplicate['action']]} · "
               f"90ms 정정 → {ACTIONS[correction['action']]}")
    if personal["report_status"] != "not_required":
        if personal["report_status"] != "completed":
            if not api_key:
                st.caption("Deep Agents 조사 브리핑을 작성하려면 왼쪽의 OpenAI 연결을 설정하세요.")
            run_report = st.button("Deep Agents로 조사 브리핑 준비", disabled=not api_key)
            if api_key and (run_report or (replay and prepare)):
                with st.spinner("현재 목표와 원본 측정을 읽고 있습니다."):
                    try:
                        answer, trace = prepare_report(openai_model(api_key), personal, notes)
                    except ValueError as error:
                        personal["report_status"] = "failed"
                        st.error(str(error))
                    except Exception:
                        personal["report_status"] = "failed"
                        st.error("브리핑 생성에 실패했습니다. API 키와 사용 한도를 확인하세요.")
                    else:
                        personal.update(report_status="completed", report=asdict(answer), trace=trace)
        if personal["report_status"] == "completed":
            st.subheader("조사 브리핑")
            st.text(personal["report"]["answer"])
            for key in personal["report"]["citations"]:
                with st.expander(notes[key].title):
                    st.text(notes[key].body)
            sources = "\n".join(
                f"- {notes[key].title} (`{key}`)" for key in personal["report"]["citations"]
            )
            report = f"# 조사 브리핑\n\n{personal['report']['answer']}\n\n## 근거\n\n{sources}\n"
            st.download_button("브리핑 다운로드", report, "nexus-investigation.md", mime="text/markdown")
    with st.expander("실행 기록 6건"):
        st.json(rows, expanded=False)
    st.download_button(
        "실행 기록 다운로드", json.dumps(rows, ensure_ascii=False, indent=2),
        "nexus-replay.json", mime="application/json",
    )
