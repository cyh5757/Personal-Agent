import json
from pathlib import Path

import streamlit as st

from .notebook_agent import openai_model
from .reproduction import PAPER, SIGNALS, Reproduction


STATUS = {
    "observe": "평가 분할 없음 · 관찰",
    "prepared": "고정 분할 검증 완료",
    "duplicate": "중복 소식 · 추가 작업 없음",
    "withdrawn": "분할 누수 발견 · 패키지 철회",
    "model_review": "Deep Agents가 읽은 근거",
}


def render_reproduction(database: Path, fixtures: Path, api_key: str | None) -> None:
    workflow = Reproduction(database, fixtures)
    st.header("재현 실험 한 건 끝내기")
    st.write("ParcelSight 합성 이미지에서 고정 임계값 기준선과 Otsu 방법을 같은 검증 분할로 비교합니다.")
    st.caption("논문 방법을 옮긴 합성 평가입니다. 원 논문의 실험 결과를 그대로 재현하는 사례가 아닙니다.")
    st.markdown(f"[Otsu 방법 원 논문]({PAPER})")
    with st.expander("이 연구를 멈춘 이유", expanded=True):
        st.write("이전 실험에서 개발용 촬영 그룹이 평가에도 섞였습니다. 독립적인 평가 분할이 필요합니다.")
    selected = st.selectbox("재현 소식", list(SIGNALS), format_func=SIGNALS.__getitem__)
    if st.button("재현 소식 접수", type="primary"):
        try:
            action = workflow.receive(selected)
        except ValueError as error:
            st.error(str(error))
        else:
            if action == "prepared" and api_key:
                try:
                    with st.spinner("이전 실패와 새 분할을 Deep Agents가 비교하고 있습니다."):
                        workflow.model_review(openai_model(api_key))
                except Exception:
                    st.warning("모델 검토에 실패했습니다. 확인된 CPU 실행 결과는 내려받을 수 있습니다.")
    evidence = workflow.result()
    log = workflow.ledger()
    if evidence:
        st.subheader("재현 패키지 준비 완료")
        result = evidence["result"]
        left, right = st.columns(2)
        left.metric("고정 임계값 · 평균 Dice", f"{result['fixed_dice']:.3f}")
        right.metric("Otsu · 평균 Dice", f"{result['otsu_dice']:.3f}")
        st.caption(f"개발용에서 고정 임계값 {result['fixed_threshold']} 선택 · "
                   f"별도 촬영 그룹의 평가 샘플 {result['test_count']}개")
        st.code("python evaluate.py", language="powershell")
        st.download_button("CPU 재현 패키지 저장", workflow.package(), "nexus-reproduction.zip",
                           mime="application/zip")
        review = next((row["review"] for row in log if row["action"] == "model_review"), None)
        if review:
            st.subheader("Deep Agents 검토")
            st.text(review["next_step"])
            st.text(review["stop_condition"])
            st.text(review["limitation"])
        elif api_key and st.button("Deep Agents로 재현 검토"):
            try:
                workflow.model_review(openai_model(api_key))
            except Exception:
                st.warning("모델 검토에 실패했습니다.")
            else:
                st.rerun()
    elif any(row["action"] == "withdrawn" for row in log):
        st.warning("정정된 분할은 개발·평가에 같은 촬영 그룹을 포함합니다. 앞서 만든 패키지를 철회했습니다.")
    if log:
        st.subheader("판단과 실행 기록")
        for row in log[:8]:
            with st.expander(STATUS[row["action"]]):
                st.json(row, expanded=False)
        st.download_button("재현 기록 저장", json.dumps(log, ensure_ascii=False, indent=2),
                           "nexus-reproduction-ledger.json", mime="application/json")
