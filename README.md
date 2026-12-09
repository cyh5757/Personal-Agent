# Personal AI Research Engineer

2026 LangChain Korea Personal Agent Hackathon 개발 초안입니다. 새 논문과 개인 프로젝트의 목표 및 실험 이력을 연결하고, 검증 가능한 후속 실험을 제안하는 에이전트를 목표로 합니다.

## 1단계 개발 범위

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
