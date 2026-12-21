# NEXUS Paper Map

[Windows x64 실행본 · v15.3](https://github.com/cyh5757/Personal-Agent/releases/download/v15.3/meto_NEXUS_Paper_Map_9326_v15_3.zip) · [GitHub Releases](https://github.com/cyh5757/Personal-Agent/releases/tag/v15.3) · [10쪽 사용 안내](distribution/guide.pdf) · [v15 실행 기록](distribution/evidence/v15.md) · [실행 방법](distribution/QUICKSTART.md)

**NEXUS 논문 지도**는 연구 질문에 맞는 선행·후속 연구를 찾고, 두 논문의 근거 문장과 쪽수를 대조해 인용할 수 있는 범위를 보여 줍니다. 논문 한 편이나 연구 질문에서 시작해 채팅으로 더 읽거나 이전 판본을 열 수 있습니다.

Windows 10·11 x64에서는 **실행본 ZIP**을 새 폴더에 전부 풀고 **Start NEXUS.exe**를 더블클릭하세요. Python이 포함돼 있습니다. 새 연구에는 인터넷 연결과 본인 OpenAI API 키가 필요하며 사용자가 승인한 범위에서 비용이 발생합니다. 키 없이 예시나 영상을 보려면 **START.html**을 여세요.

처음 실행하면 논문 지도와 지식 위키가 비어 있습니다. 예시 지도는 직접 선택할 때만 열리며, 완료한 연구가 있으면 마지막으로 열었던 검증된 판본을 복원합니다.

ZIP의 **START.html → 실제 동작 보기**에서 빈 연구실에 논문 제목을 넣고 지지·보완·반박의 근거를 대조하는 과정을 볼 수 있습니다. 첫 채팅에서 피인용 논문 검색과 위키 추가를 요청해 지도는 18편에서 28편으로, 위키는 17편에서 20편으로 늘었습니다. [2분 58초 영상의 입력과 원문 근거](distribution/evidence/verification-v15.json)에는 검색 도구와 실행 결과, 같은 입력의 재사용 기록, 이전 지지 오판을 다시 검토한 결과가 담겨 있습니다.

[설명서의 v15 실제 OpenAI 실행](distribution/evidence/live-v15.json)에서 지도는 19편에서 32편으로, 원문 독해는 3편에서 5편을 거쳐 8편으로 늘었습니다. 비교 23건 중 문헌 소개 1건을 확인하고 22건은 보류했습니다. [실행 사례별 안내](distribution/evidence/v15.md)에서 실제 모델 호출과 공개 색인 조회, 로컬 재생을 구분했습니다. [이전 v14 실행](distribution/evidence/live-v14.md)도 보관했습니다.

[출처와 라이선스](THIRD_PARTY_NOTICES.md) · [공개 위키 목차](demo/wiki/_index.md)

압축을 모두 풀고 **Start NEXUS.exe**를 실행합니다. 하단의 **예시 지도 보기**와 **예시 실행 기록 재생**은 키 없이 선택할 수 있습니다. ZIP에 포함된 `START.html`에서는 실행 안내, 발표 영상과 연구 사례를 볼 수 있습니다.

## 연구 목표와 연결 근거

- ZIP 안의 **REVIEW.html**에서 같은 첨부 논문의 검토 결과가 관심 문구에 따라 어떻게 달라지는지 90초 안에 확인합니다. [원래 대조 기록](evidence/fit.json), [개인화 재생](evidence/personalization.json), [실행 기록 15건](evidence/records.json)을 구분했습니다. 배포 문서의 상대 링크는 압축을 푼 폴더 기준입니다.
- **연구 기록**에서 두 연구를 함께 열고 지도 위의 **공통 문헌**을 누르세요. 금색 점선은 함께 인용한 문헌입니다. 중간 논문을 거치는 인용 경로를 지도에 강조하고 쪽별 근거를 확인합니다. [원문 식별자 대조](nexus_resume/wiki_bridges.py)는 저장한 원문에서 찾은 DOI와 arXiv 번호만 사용합니다. 관계의 지지 여부는 별개입니다.
- **연구 기준**은 관심 문구와 직접 관련 선호를 로컬에 저장합니다. [판정 정책](nexus_resume/wiki_radar.py)은 동일한 작업을 재사용하고, 거절과 검토 완료를 후속 편입에 적용합니다. 문구 일치로 대조하므로 동의어를 누락할 수 있습니다.
- v14는 2026 LangChain Personal Agent Hackathon에 제출한 버전입니다. [OpenAI API로 실행한 6개 장면](distribution/evidence/live-v14.md)에서 채팅으로 논문을 더 읽고 인용 관계를 확인한 과정과 [검증 기록](distribution/evidence/live-v14.json)을 볼 수 있습니다. 이전 버전도 보관했습니다. [v13](releases/meto_NEXUS_Paper_Map_9326_v13.zip) · [v12](releases/meto_NEXUS_Paper_Map_9326_v12.zip)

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

화면 상태와 명령 목록은 [wiki_workspace.py](nexus_resume/wiki_workspace.py), 실행과 중단 처리는 [wiki_web.py](nexus_resume/wiki_web.py), 시각화는 [wiki_live.html](nexus_resume/wiki_live.html)에 있습니다.

## v15

ZIP의 `START.html → v15 검증 사례 열기`에서 키 없이 같은 PDF에 대한 제안과 보류, 거절, 표 V 대조, 공개 색인 변화를 확인합니다. 새 연구나 연구 채팅은 본인의 OpenAI 키와 전송 승인이 필요합니다. Google Drive의 공개 링크나 데스크톱 OAuth 연결로 파일 한 편을 첨부할 수 있습니다. 로그인과 파일 전송은 모의 시험까지 진행했습니다.

- [지표 재검토](nexus_resume/wiki_claims.py)와 [목표 판단](nexus_resume/wiki_radar.py)은 저장한 구절과 보고서의 한계를 확인합니다.
- [공개 색인 감지](nexus_resume/wiki_watch.py)는 동의한 한 연구만 조회합니다. [합성 입력으로 검증한 변경](distribution/evidence/watch-v15.json)과 [실제 OpenAlex 조회](distribution/evidence/field-v15.json)를 구분했습니다.
- [실행 기록](nexus_resume/wiki_trail.py)과 [Drive 첨부](nexus_resume/wiki_drive.py)를 추가했습니다. Google Cloud의 데스크톱 앱 설정은 각 사용자가 관리합니다.

## v15.3 제출 파일 확인

`meto_NEXUS_Paper_Map_9326_v15_3.zip`은 89,514,684바이트입니다. SHA-256 `e164b33def387cc838a855e084408834a570d3b10abc569c8df34d9edfb36eb7`

## v15.2 제출 파일 확인

`meto_NEXUS_Paper_Map_9326_v15_2.zip`은 89,013,612바이트입니다. SHA-256 `e343958432533a04a6ddcf51eea3e4199f05442ab206a494f20c00c00314fade`

## v15.1 제출 파일 확인

`meto_NEXUS_Paper_Map_9326_v15_1.zip`은 77,082,484바이트입니다. SHA-256 `63398d073199102e42f74d32ef2cebfd6e21028cd7b2aad4ab1efc276b5e0ed3`

이전 버전도 보관했습니다. `meto_NEXUS_Paper_Map_9326_v15.zip`은 51,426,618바이트입니다. SHA-256 `f09337faf1dacfb28f8493d50aad7f05689d9d5de43867879079cae9801eac52`

## v14 제출 파일 확인

대회에 업로드한 `meto_NEXUS_Paper_Map_9326_v14.zip`은 52,240,399바이트입니다. PowerShell에서 아래 명령을 실행해 결과를 비교할 수 있습니다.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\releases\meto_NEXUS_Paper_Map_9326_v14.zip
```

SHA-256 `8b88b85a4078482864bd9726548a801ac88c3ba25d64682791f547f97187ab3d`
