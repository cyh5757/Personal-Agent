# 3분 시연 대본

## 0:00–0:25 · 문제와 목표

“연구자가 새 논문을 발견해도 기존 실험과 연결해 검증 계획을 만드는 데 시간이 듭니다. 이 예시 프로젝트의 목표는 해상도를 높일 때 세그멘테이션 Dice를 유지하는 것입니다.”

## 0:25–1:25 · Deep Agents 제안

API 키를 화면에 표시하지 않고, 새 SQLite 파일에서 아래 명령을 실행합니다.

```powershell
python -m research_engineer.demo --database submission-demo.sqlite3 ingest --live
```

“Swin Transformer V2 논문과 프로젝트의 기존 위치 편향 방식을 연결했습니다. Deep Agents가 반환한 가설, 비교할 기준 실험, 측정 지표를 확인할 수 있습니다.”

출력에 나온 실제 근거와 제안만 설명합니다. 모델 응답이 길면 사전 실행 화면을 사용합니다.

## 1:25–2:10 · 검증과 승인

검증 결과와 정책 결정, 제안 ID를 보여줍니다. 승인 대기가 확인된 경우 출력된 ID를 사용합니다. 아래는 첫 제안 ID가 1인 예입니다.

```powershell
python -m research_engineer.demo --database submission-demo.sqlite3 review 1 approve
```

“검증기는 기준 실험과 논문 근거가 포함됐는지 확인합니다. 사용자가 검토하면 승인 상태가 저장됩니다.”

## 2:10–2:45 · 중복 억제와 사용량

같은 파일에 다시 논문을 입력해 `silent` 결과를 보여줍니다. 처음 실행에서 출력된 토큰 수와 지연 시간, 설명서에 기록한 실제 사용량 기반 추정비용을 보여줍니다.

```powershell
python -m research_engineer.demo --database submission-demo.sqlite3 ingest --live
python -m research_engineer.demo --database submission-demo.sqlite3 history --limit 2
```

최근 두 건의 기록에서 중복 판단과 기존 승인 상태를 함께 보여줍니다.

## 2:45–3:00 · 마무리

“논문에서 검증 가능한 실험 계획까지 한 흐름으로 정리하고, 판단과 사용자 검토 결과를 추적할 수 있습니다.”
