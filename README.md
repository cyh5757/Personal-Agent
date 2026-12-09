# R&D Nexus

R&D Nexus는 연구 목표, 프로젝트, 실험 관측, 근거, 판단을 연결하는 로컬 우선 연구 지식 저장소입니다. 개발 기준은 [통합 개발 명세 v3.0](index.html)입니다.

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
