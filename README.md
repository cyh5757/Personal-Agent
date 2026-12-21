# R&D Nexus

## NEXUS Paper Map · 논문 연구실

[Windows x64 실행본 · v15.3](https://github.com/cyh5757/Personal-Agent/releases/download/v15.3/meto_NEXUS_Paper_Map_9326_v15_3.zip) · [GitHub Releases](https://github.com/cyh5757/Personal-Agent/releases/tag/v15.3) · [10쪽 사용 안내](nexus-9326/distribution/guide.pdf) · [v15 실행 기록](nexus-9326/distribution/evidence/v15.md) · [실행 방법](nexus-9326/distribution/QUICKSTART.md)

**NEXUS 논문 지도**는 연구 질문에 맞는 선행·후속 연구를 찾고, 두 논문의 근거 문장과 쪽수를 대조해 인용할 수 있는 범위를 보여 줍니다. 논문 한 편이나 연구 질문에서 시작해 채팅으로 더 읽거나 이전 판본을 열 수 있습니다.

Windows 10·11 x64에서는 **실행본 ZIP**을 새 폴더에 전부 풀고 **Start NEXUS.exe**를 더블클릭하세요. Python이 포함돼 있습니다. 새 연구에는 인터넷 연결과 본인 OpenAI API 키가 필요하며 사용자가 승인한 범위에서 비용이 발생합니다. 키 없이 예시나 영상을 보려면 **START.html**을 여세요.

처음 실행하면 논문 지도와 지식 위키가 비어 있습니다. 예시 지도는 직접 선택할 때만 열리며, 완료한 연구가 있으면 마지막으로 열었던 검증된 판본을 복원합니다.

ZIP의 **START.html → 실제 동작 보기**에서 빈 연구실에 논문 제목을 넣고 지지·보완·반박의 근거를 대조하는 과정을 볼 수 있습니다. 첫 채팅에서 피인용 논문 검색과 위키 추가를 요청해 지도는 18편에서 28편으로, 위키는 17편에서 20편으로 늘었습니다. [2분 58초 영상의 입력과 원문 근거](nexus-9326/distribution/evidence/verification-v15.json)에는 검색 도구와 실행 결과, 같은 입력의 재사용 기록, 이전 지지 오판을 다시 검토한 결과가 담겨 있습니다.

[설명서의 v15 실제 OpenAI 실행](nexus-9326/distribution/evidence/live-v15.json)에서 지도는 19편에서 32편으로, 원문 독해는 3편에서 5편을 거쳐 8편으로 늘었습니다. 비교 23건 중 문헌 소개 1건을 확인하고 22건은 보류했습니다. [실행 사례별 안내](nexus-9326/distribution/evidence/v15.md)에서 실제 모델 호출과 공개 색인 조회, 로컬 재생을 구분했습니다. [이전 v14 실행](nexus-9326/distribution/evidence/live-v14.md)도 보관했습니다.

[논문 지도 소스와 배포 해시](nexus-9326/PAPER_MAP.md)

공개 논문이나 연구 계획에서 출발해 관련 연구의 원문과 논증을 연결합니다. 연구 채팅에서 이전 연구를 함께 열고, 지도를 바꾸거나 새 문헌을 조사할 수 있습니다. 답이 오기 전에 새 메시지를 보내면 진행 중인 채팅 작업의 방향을 바꿉니다.

## 첫 서비스 · 재현 실험 한 건

**논문 재현** 탭에서 보류된 ParcelSight 평가를 다시 시작합니다. 관련 인코더 소식은 관찰로만 기록합니다. 검증 분할이 들어오면 개발·평가 촬영 그룹이 분리됐는지 확인하고, 고정 임계값 기준선과 Otsu 방법의 평균 Dice를 같은 합성 영상과 마스크에서 실제 계산합니다. 분할 정정으로 촬영 그룹이 겹치면 해당 패키지를 철회합니다.

**CPU 재현 패키지 저장**에서 받은 ZIP을 풀고 `python evaluate.py`를 실행하면 입력 파일과 러너 해시를 검증한 뒤 결과 JSON을 출력합니다. `expected-result.json`과 비교할 수 있습니다. 이 작은 합성 실험은 Otsu 방법을 적용한 평가이며, 원 논문의 수치를 재현한 실험은 아닙니다. Deep Agents 연결 시 보류 이유, 새 분할과 실제 계산 결과를 인용해 후속 확인 방법을 검토합니다.

## v5 · Intellectual Partner

최신 제품 방향은 [v5 기획서](nexus_intellectual_partner_v5.html)입니다. 첫 화면 **새로운 가능성**에서는 보류했던 연구와 그 이유를 저장하고, 새 자료가 실제 제약과 관련 있는지 확인합니다.

1. **현미경 영상 인코더 공개**를 접수하면 공개 영상·분할 라벨 부족 문제가 해결되지 않아 관찰로 기록됩니다.
2. **공개 영상과 분할 라벨의 자료 목록 도착**을 접수하면 공개 연구용 이용조건과 자료 목록을 근거로 보류된 연구만 재검토 대상으로 올립니다. 폐기된 생각은 건너뜁니다.
3. 모델 키를 연결하면 Deep Agents가 가설과 최소 검증을 제안하고, 독립 실행이 반대 근거를 검토합니다. 근거가 갖춰진 계획은 사용자가 진행·보류·거절할 수 있습니다.
4. 동일 자료 재접수는 중복으로 기록됩니다. **이미지 이용 범위 정정**을 접수하면 기존 기회를 철회합니다.

공개 화면은 합성 데이터로 재현합니다. 로컬에서 같은 사례를 재현하려면 먼저 **샘플 의도 불러오기**를 누릅니다. 개인 기록은 **나의 생각**에 추가하고 OpenAI 사용 여부를 의도마다 설정할 수 있습니다. 라이브 자료 검색, 실제 라이선스 조사, GPU 실험은 후속 범위입니다. [v5 시연 순서](submission/v5-demonstration.md)

R&D Nexus는 연구 목표, 프로젝트, 실험 관측, 근거, 판단을 연결하는 로컬 우선 연구 지식 저장소입니다. 개발 기준은 [통합 개발 명세 v3.0](index.html)입니다.

## 웹 작업 공간

**실험 조사** 탭에서는 같은 체크포인트의 이전·새 평가와 새 후보의 평가를 대조합니다. Deep Agents를 연결하고 실험 결과를 접수하면 대조 실험, 모델·평가 변경, 과거 실패를 읽고 GPU 예산 안에서 다음 확인 작업과 판정 기준을 제안합니다. [합성 실험 자료](fixtures/parcel-failure-cases.json)

앱에서 프로젝트와 실험 노트를 열고, 연결된 노트와 백링크를 따라갈 수 있습니다. 질문을 보내면 Deep Agents가 공유를 허용한 노트만 검색하고 본문을 읽습니다. 답변의 근거 버튼을 누르면 해당 노트를 엽니다.

### 내 PC에서 사용

Python 3.11 이상에서 실행합니다.

```powershell
python -m pip install -r requirements.txt
$env:NEXUS_DATA_DIR = "$PWD/.nexus-data"
python -m streamlit run app.py --server.address 127.0.0.1
```

브라우저에서 `http://127.0.0.1:8501`을 엽니다. 개인 노트와 링크는 `.nexus-data/nexus.sqlite3`에 저장합니다. 노트별로 OpenAI 전송을 허용할 수 있습니다. 앱의 OpenAI 연결 메뉴에서 세션 키를 입력하거나 로컬 환경 변수 `OPENAI_API_KEY`를 사용합니다.

### 무료 데모 배포

[Streamlit Community Cloud](https://share.streamlit.io/)에 GitHub 계정으로 로그인한 뒤 **Create app**에서 `cyh5757/Personal-Agent`, 브랜치 `main`, 파일 `app.py`를 선택합니다. Advanced settings에서 Python 3.12를 선택할 수 있습니다. 저장소의 `requirements.txt`가 웹 앱과 Deep Agents 의존성을 설치합니다. [공식 배포 가이드](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

공개 배포에서는 `NEXUS_DATA_DIR`을 구성하지 않습니다. 기본값은 합성 데이터만 불러오는 세션 데모입니다. 방문자가 모델을 사용할 때는 자신의 OpenAI 키를 세션에 입력합니다. 호스팅과 OpenAI API 사용료는 별도입니다.

배포 후 **샘플 연구 불러오기**를 누르고 프로젝트에서 목표와 판단 노트를 엽니다. OpenAI 연결을 설정한 뒤 “160ms 관측을 90ms로 정정한 뒤에는 판단이 어떻게 바뀌었어?”라고 질문하고 답변의 근거 노트를 열어 확인합니다.

### 대회 시연

1. 왼쪽에서 프로젝트를 고르고 **작업 공간 → 샘플 측정 접수**를 누릅니다. 목표를 비교하고 조사 초안을 바로 준비합니다.
2. **다음 작업**에서 근거를 열고 계획을 확정하거나 거절합니다. 확정하면 조사 계획을 Markdown으로 저장할 수 있습니다.
3. 같은 이벤트를 다시 보낸 뒤 정정본을 접수합니다. 판단 기록에 침묵과 이전 조사 무효화가 함께 남습니다.

Deep Agents 연결에 키가 있으면 접수할 때 목표와 관측을 읽어 브리핑을 작성합니다. 키가 없으면 화면에 **규칙 기반 초안**으로 표시됩니다. 비교용 **재현 검증** 탭에서는 현재 작업 공간의 기록을 바꾸지 않고 목표와 집중 상태를 비교할 수 있습니다. LangSmith 원격 추적은 꺼져 있고, 도구 호출과 판단은 SQLite와 다운로드 가능한 JSON으로 확인합니다.

로컬 실행에서는 왼쪽에서 **내 프로젝트**를 선택해 모델·데이터·장비와 목표를 등록한 뒤 **내 벤치마크 입력**에서 실측값을 접수합니다. 프로젝트의 근거를 OpenAI에 보낼 경우 왼쪽에서 해당 옵션을 켭니다. [제출 설명서](submission/overview.md) · [3분 시연 대본](submission/demo-script.md)

왼쪽의 **프로젝트**를 바꾸면 해당 분야의 작업 공간과 재현 사례가 열립니다. 분야마다 목표와 집중 여부를 따로 저장합니다. 세 샘플은 합성 사례이며, 같은 판단 코드가 다음 세 흐름을 처리합니다.

- **택배 라벨 검사**는 추론 목표 100ms, 최초 관측 160ms, 대기열 시간을 제외한 정정 90ms, 완화 목표 200ms입니다. [이벤트 데이터](fixtures/parcel-label-replay.json) · [원시 측정 100건](fixtures/parcel-line-a-03-samples.csv)
- **온라인 강의 실시간 자막**은 자막 준비 목표 300ms, 최초 관측 460ms, 재생 버퍼를 제외한 정정 270ms, 완화 목표 500ms입니다. [이벤트 데이터](fixtures/lecture-captions-replay.json)
- **사내 도움말 문서 검색**은 검색 응답 목표 700ms, 최초 관측 980ms, 클라이언트 재시도 대기를 제외한 정정 620ms, 완화 목표 1,100ms입니다. [이벤트 데이터](fixtures/knowledge-search-replay.json)

## v3.0 개발 초안 실행

첫 구현 범위는 [Ontology 완료 조건](03_ontology.html)과 [재현 시나리오 T01–T05](07_delivery.html)입니다. 합성 지연시간 이벤트를 SQLite에 재생합니다. 아래는 PowerShell 예시입니다.

```powershell
$env:PYTHONPATH = "src"
$project = "20261209-0000-4000-8000-000000000000"
python -m research_engineer.nexus replay fixtures/nexus-latency-replay.json
python -m research_engineer.nexus history $project
python -m research_engineer.nexus export-vault $project nexus-vault
```

- **목표 위반** — 목표 100ms와 비교 가능한 160ms 측정에서 60ms Gap 및 조사 초안을 만듭니다. 장비, 데이터, 모델 버전 등 측정 조건이 다르면 비교 불가로 기록합니다.
- **중복·정정·해결** — 동일 이벤트는 침묵으로 응답합니다. 90ms 정정은 원래 관측을 보존하고 이전 Gap과 조사 초안을 무효화합니다. 신규 측정으로 회복하면 Gap을 해결 상태로 기록합니다. 목표를 200ms로 변경하면 같은 160ms 측정을 새 목표로 재평가합니다.
- **지식 연결** — Obsidian에서 새 `nexus-vault` 폴더를 vault로 열고 `Project.md`에서 목표·요구사항·실험·관측·판단·Gap을 따라갈 수 있습니다. 링크와 백링크는 내부 Markdown 링크로 구성됩니다. 내보내기는 새 폴더에 스냅샷을 생성합니다. SQLite와 Markdown 편집 내용의 동기화는 후속 범위입니다.

재생 파일은 배열 순서대로 이벤트를 적용하고 각 이벤트를 독립 트랜잭션으로 커밋합니다. 중복 이벤트는 다른 이벤트나 스냅샷을 추가하지 않습니다. 처음부터 다시 실행할 때는 명령 이름 앞에 `--database 새로운이름.sqlite3`를 붙이세요. 기존 vault는 유지되므로 새 이름으로 내보내야 합니다.

각 프로젝트의 초안은 지연시간 목표 하나와 가장 최근 관측을 비교합니다. 정정 대상과 과거 판단은 이력에서 조회할 수 있습니다. 조사 초안에는 스냅샷 버전, 근거 ID, 필요한 읽기 도구를 기록합니다. 실행 계약의 권한·예산 검사, Deep Agents 도구 호출, 승인 실행, 이벤트 자동 수집은 v3.0 후속 단계입니다. 아래 논문 제안 데모는 이전 구현으로 별도 실행할 수 있습니다.

## 기존 논문 제안 데모

- 이벤트 계약은 출처, 프로젝트 식별자, 원본 사용자 지시, 시간대가 포함된 시각을 보존합니다.
- 온톨로지는 객체와 관계의 허용 조합을 검증합니다.
- Master와 Verifier는 제안과 독립 검증의 입력 및 출력 계약을 갖습니다.
- 정책은 우선순위 점수를 계산해 침묵, 묶음 보고, 알림, 승인 요청, 행동 제안, 거절을 결정합니다. 이 결정은 실행 권한을 부여하지 않습니다.

SQLite에 논문 이벤트, 제안, 검증 결과와 승인 결정을 저장합니다. 같은 프로젝트에 동일 논문을 다시 입력하면 침묵으로 기록합니다. 기본 데모는 합성 논문과 고정 제안을 사용하며, 승인 후에는 상태를 저장합니다.

```powershell
$env:PYTHONPATH = "src"
python -m research_engineer.demo ingest
python -m research_engineer.demo review 1 approve
python -m research_engineer.demo ingest
python -m research_engineer.demo history --limit 2
```

새 데이터베이스의 첫 제안 ID는 1입니다. 기존 데이터베이스에서는 출력된 ID를 사용하세요. 새 실행 기록은 `--database` 옵션으로 별도 파일에 저장할 수 있습니다.

## 로컬 검증

Python 3.11 이상의 PowerShell에서 실행합니다. 계약 테스트는 외부 의존성이나 API 키 없이 실행됩니다.

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

패키지 설치가 가능한 환경에서는 다음 명령으로 설치된 Deep Agents 버전과 생성 함수의 인자 계약을 확인합니다. 이 검사는 모델을 호출하지 않습니다.

```powershell
python -m pip install -e ".[agent]"
python -m research_engineer.check_sdk
```

## Deep Agents 실행

`OPENAI_API_KEY`를 환경 변수로 설정한 뒤 아래 명령을 실행합니다. `MASTER_MODEL`로 모델을 변경할 수 있습니다.

```powershell
python -m research_engineer.demo --database research-live.sqlite3 ingest --live
```

이 모드는 [Swin Transformer V2](https://arxiv.org/abs/2111.09883)의 공개 논문 스냅샷과 예시 프로젝트 기록을 모델에 전달합니다. 제안과 함께 토큰 메타데이터와 응답 시간을 기록합니다. 같은 명령을 다시 실행하면 중복으로 기록하고 모델을 재호출하지 않습니다. 검증기는 논문 및 기준 실험의 근거 ID와 평가 지표 존재 여부를 확인합니다. 실험 실행과 논문 자동 수집은 후속 범위입니다.
