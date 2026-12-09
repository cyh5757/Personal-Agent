import os
from pathlib import Path
from tempfile import TemporaryDirectory

import streamlit as st

from research_engineer.nexus.competition_ui import render_competition
from research_engineer.nexus.notebook import Note, Notebook
from research_engineer.nexus.notebook_agent import ask_notebook, openai_model


FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO_CASES = {
    "parcel": ("택배 라벨 검사", "parcel-label-replay.json"),
    "captions": ("온라인 강의 실시간 자막", "lecture-captions-replay.json"),
    "search": ("사내 도움말 문서 검색", "knowledge-search-replay.json"),
}


def open_note(note_id: str) -> None:
    st.session_state["requested_note"] = note_id


def note_links(label: str, links: list[str], notes: dict[str, Note]) -> None:
    if not links:
        return
    st.caption(label)
    for key in links:
        st.button(
            notes[key].title, key=f"{label}-{key}", on_click=open_note, args=(key,),
        )


def edit_note(notebook: Notebook, notes: dict[str, Note], existing: Note | None = None) -> None:
    key = existing.id if existing else "new"
    with st.expander("노트 수정" if existing else "새 노트"):
        with st.form(f"editor-{key}", clear_on_submit=not existing):
            title = st.text_input("제목", existing.title if existing else "", max_chars=160)
            body = st.text_area("내용", existing.body if existing else "", max_chars=20000)
            links = st.multiselect(
                "연결할 노트", [item for item in notes if item != key],
                default=list(existing.links) if existing else [], format_func=lambda item: notes[item].title,
            )
            shareable = st.checkbox(
                "이 노트를 OpenAI 질문의 근거로 사용할 수 있게 허용",
                value=existing.shareable if existing else False,
            )
            if st.form_submit_button("노트 저장"):
                try:
                    note_id = notebook.save(title, body, links, shareable=shareable,
                                            note_id=existing.id if existing else None)
                except ValueError as error:
                    st.error(str(error))
                else:
                    st.session_state.pop("answer", None)
                    open_note(note_id)
                    st.rerun()


def main() -> None:
    st.set_page_config(page_title="R&D Nexus", layout="wide")
    st.markdown("""
        <style>
        .block-container { max-width: 1120px; padding-top: 3.25rem; }
        h1, h2 { letter-spacing: -.035em; }
        [data-testid="stText"] { white-space: pre-wrap; overflow-wrap: anywhere; }
        [data-testid="stColumn"]:first-child { border-right: 1px solid #D4DBCF; padding-right: 1rem; }
        @media (max-width: 700px) {
          [data-testid="stColumn"]:first-child { border-right: 0; padding-right: 0; }
        }
        </style>
        """, unsafe_allow_html=True)
    st.title("R&D Nexus")
    st.write("연구 노트를 연결하고, Deep Agents에게 그 근거를 물어보세요.")

    data_directory = os.getenv("NEXUS_DATA_DIR")
    if data_directory:
        root = Path(data_directory).expanduser()
        root.mkdir(parents=True, exist_ok=True)
    else:
        if "demo_directory" not in st.session_state:
            st.session_state.demo_directory = TemporaryDirectory(prefix="nexus-demo-")
        root = Path(st.session_state.demo_directory.name)
    notebook = Notebook(root / "nexus.sqlite3")
    with st.sidebar.expander("OpenAI 연결"):
        session_key = st.text_input("OpenAI API 키", type="password")
        st.caption("입력한 키는 현재 세션에서 사용합니다. API 사용료는 키 소유 계정에 청구됩니다.")
    api_key = session_key or (os.getenv("OPENAI_API_KEY") if data_directory else None)
    case_id = st.selectbox(
        "시연 분야", list(DEMO_CASES), format_func=lambda key: DEMO_CASES[key][0],
    )
    case_label, filename = DEMO_CASES[case_id]
    fixture = FIXTURES / filename
    notebook_tab, competition_tab = st.tabs(["연구 노트", "대회 시연"])
    with notebook_tab:
        render_notebook(notebook, fixture, api_key, editable=bool(data_directory))
    with competition_tab:
        render_competition(notebook, fixture, case_id, case_label, api_key)


def render_notebook(notebook: Notebook, fixture: Path, api_key: str | None, *, editable: bool) -> None:
    notes = notebook.notes()
    navigation, workspace = st.columns([1, 2], gap="large")

    with navigation:
        st.header("노트")
        st.caption("개인 작업 공간 · SQLite에 저장" if editable else "합성 데이터 · 세션 데모")
        if st.button("샘플 연구 불러오기", type="primary"):
            open_note(notebook.load_sample(fixture))
            notes = notebook.notes()
        requested = st.session_state.pop("requested_note", None)
        if requested in notes:
            st.session_state.selected_note = requested
        selected = st.selectbox(
            "열어 볼 노트", list(notes), format_func=lambda item: notes[item].title,
            key="selected_note", placeholder="샘플 연구를 불러오세요",
        )
        if editable:
            edit_note(notebook, notes)

    with workspace:
        if selected:
            note = notes[selected]
            st.header(note.title)
            st.text(note.body)
            note_links("연결된 노트", [key for key in note.links if key in notes], notes)
            note_links("이 노트를 가리키는 노트", [
                key for key, other in notes.items() if selected in other.links
            ], notes)
            if editable:
                edit_note(notebook, notes, note)
        else:
            st.info("샘플 연구를 불러오면 프로젝트의 목표·측정·판단을 따라갈 수 있습니다.")

        st.divider()
        st.header("Deep Agents에게 질문")
        st.caption("공유를 허용한 노트의 제목과 본문, 질문을 OpenAI에 전달할 수 있습니다.")
        if not api_key:
            st.caption("질문하려면 왼쪽의 OpenAI 연결을 설정하세요.")
        with st.form("ask"):
            question = st.text_area(
                "질문", placeholder="관측을 정정한 뒤에는 판단이 어떻게 바뀌었어?",
                max_chars=2000,
            )
            submitted = st.form_submit_button("근거 찾아 답하기", disabled=not api_key or not notes)
        if submitted and question.strip():
            st.session_state.pop("answer", None)
            with st.spinner("관련 노트를 읽고 있습니다."):
                try:
                    st.session_state.answer = ask_notebook(openai_model(api_key), notes, question, selected)
                except ValueError as error:
                    st.error(str(error))
                except Exception:
                    st.error("모델에 연결하지 못했거나 답변 한도에 도달했습니다. API 키와 사용 한도를 확인하세요.")
        if answer := st.session_state.get("answer"):
            st.subheader("답변")
            st.text(answer.answer)
            note_links("읽은 근거", [key for key in dict.fromkeys(answer.citations) if key in notes], notes)


main()
