# NEXUS Paper Map

[Windows x64 실행본 다운로드](https://github.com/cyh5757/Personal-Agent/raw/main/nexus-9326/releases/meto_NEXUS_Paper_Map_9326_v12.zip) · [출처와 라이선스](THIRD_PARTY_NOTICES.md) · [공개 위키 목차](demo/wiki/_index.md)

압축을 모두 풀고 **Start NEXUS.exe**를 실행합니다. 처음에는 **예시 위키**와 실행 기록을 키 없이 열어볼 수 있습니다. ZIP에 포함된 `START.html`에서는 실행 안내, 발표 영상과 연구 사례를 볼 수 있습니다.

## 연구 채팅

1. 모델 메뉴에서 본인의 OpenAI API 키를 붙여넣거나 키 하나가 든 파일을 선택합니다. 로컬 서버 메모리에만 보관하며 연결 해제, 서버 종료 또는 한 시간 동안 사용하지 않으면 연결이 풀립니다.
2. 모델과 추론 강도, 누적 한도를 확인합니다. 첫 채팅에서 이 탭의 사용 범위를 승인합니다. 지도 조작을 포함해 채팅은 선택한 모델의 API를 사용합니다. 지도 버튼과 저장된 기록 열람은 직접 사용할 수 있습니다.
3. **새 연구**에서 공개 PDF를 놓거나 논문명, 연구 계획, 공개 PDF 폴더를 지정합니다. 완료한 연구는 **연구 기록**에서 다시 열거나 함께 볼 수 있습니다. 통합 지도에서 새 원문을 추가하려면 먼저 어느 연구에 반영할지 지정합니다.
4. 연구 도중 설명이나 지시를 바꾸려면 새 메시지를 **전송**합니다. 작성 중에는 이전 작업이 계속됩니다. 전송하면 이전 요청의 남은 작업이 중단됩니다. 위키를 쓰고 있다면 마지막 검증본을 확인한 다음 이어갑니다. 입력란이 비어 있을 때 **■**를 누르면 중지만 합니다. 이미 보낸 요청에는 비용이 발생할 수 있습니다.

### 직접 확인할 예시

- “이전에 읽은 두 연구를 같이 열고 아직 원문을 못 본 자료만 연도별로 보여 줘.”
- “아니, 배치는 그대로 두고 서지 정보만 숨겨 줘.”
- “지금 선택한 논문을 인용한 최근 연구를 찾아줘. 일단 후보만 보자.”
- “기준 논문을 인용한 새 논문을 검증해서 이 위키에 추가하고 끝나면 상향 트리로 보여 줘.”

마스터는 현재 요청, 직전 질문과 화면의 작업 요약, 실제 범주와 선택 논문, 필요한 공개 문헌 정보와 근거, 사용량을 OpenAI에 보냅니다. 문헌 검색에는 공개 색인을 사용합니다. 선택한 파일과 한도 변경, 새 연구 실행은 별도 화면에서 확인합니다. 과금 표시는 이 설치본의 사용량 추정치입니다.

## 소스에서 실행

Python 3.11 환경에서 이 디렉터리로 이동한 뒤 실행합니다. Node.js는 브라우저 코드 테스트에만 사용합니다.

```sh
python -m pip install -r requirements-wiki.txt
python -m nexus_resume.wiki_web
```

```sh
python -m unittest discover -s tests -q
node --test tests/test_wiki_live_ui.cjs tests/test_wiki_ui.cjs
python -m nexus_resume.wiki --verify demo
```

화면 상태와 명령 목록은 [wiki_workspace.py](nexus_resume/wiki_workspace.py), 실행과 중단 처리는 [wiki_web.py](nexus_resume/wiki_web.py), 시각화는 [wiki_live.html](nexus_resume/wiki_live.html)에 있습니다. 다운로드한 ZIP의 SHA-256은 `f5a7a47c6f4510f748deaf802acc45b61be39c354663b827f82002454044d248`입니다.
