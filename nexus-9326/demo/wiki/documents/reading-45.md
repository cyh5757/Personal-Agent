---
name: reading-45
description: "Interpretability and fairness evaluation of deep learning models on MIMIC-IV dataset"
---

# Interpretability and fairness evaluation of deep learning models on MIMIC-IV dataset

Chuizheng Meng, Loc Trinh, Nan Xu, James Enouen, Yan Liu (2022) · https://arxiv.org/abs/2102.06761

arXiv v1 · [[category-4]] 검증 방법론 · [[concept-13]] 특징 추출 · [[concept-3]] 충실성 · [[concept-11]] 신뢰성 · [[concept-1]] attention 가중치

## 방법
MIMIC-IV ICU 코호트에서 생존/사망 예측을 위한 여러 딥러닝 모델(LSTM, TCN, Transformer, IMV-LSTM, AutoInt)을 학습한 뒤, 해석 기법들의 특징 중요도 추정 성능을 ROAR(remove and retrain)로 평가하고, 이후 보호속성별 AUC로 공정성과 치료 격차를 점검한 다음, 해석 결과와 공정성 지표의 연결을 추가로 분석했다.

## 논지
이 논문은 MIMIC-IV에서 가장 잘 동작한 해석 방법이 중요한 임상 특징을 실제로 잘 찾아내며, 일부 치료 격차와 공정성 차이가 존재하지만 여러 사망 예측 모델은 전반적으로 공정하고 IMV-LSTM이 가장 우수하다고 주장한다. 또한 특징 중요도와 공정성 지표 사이에 연결이 있어, 해석 결과가 잠재적 편향을 점검하는 데 도움이 된다고 본다.

## 근거 · 2쪽
ROAR로 해석 방법을 비교한 결과 ArchDetect가 전 모델에서 가장 빠르게 성능을 떨어뜨려, 특징 중요도 순위를 가장 잘 매겼다고 평가했다.

https://arxiv.org/pdf/2102.06761#page=2

## 근거 · 13쪽
치료 격차 분석에서 연령, 보험 등은 교란요인 가능성이 커서 차별 여부를 정확히 판단하기 어렵다고 했고, 그래서 인과분석이 필요하다고 제안했다.

https://arxiv.org/pdf/2102.06761#page=13

## 근거 · 22쪽
attention 해석 가능성 논쟁 관련 선행 연구로 ‘attention is not explanation’과 그에 대한 비판, 공정성·해석가능성의 연관 문헌을 인용 목록으로 나열한다.

https://arxiv.org/pdf/2102.06761#page=22

## 근거 · 23쪽
부록 A.1에서 MIMIC 계열 EHR 특징 164개를 인구통계, 입원 정보, 동반질환, 검사, 활력징후 등으로 분류해 제시한다.

https://arxiv.org/pdf/2102.06761#page=23

## 서지와 논증 관계
[[work-w4225323865]]

- [[relation-107]] · 판단 유보 · 문헌 소개 → [[work-w3030406438]]
- [[relation-130]] · 판단 유보 · 판단 유보 ← [[work-w4387355345]]
- [[relation-182]] · 판단 유보 · 판단 유보 → [[work-w2171469118]]
- [[relation-183]] · 판단 유보 · 판단 유보 → [[work-w2113459411]]

## 한계
제공된 블록에는 저자의 attention 해석 주장, 조건별 검증 결과, 또는 Jain과 Wallace에 대한 직접 반박이 없어서 논문의 핵심 논지와 한계를 이 부분만으로 확정할 수 없다.

[[argument]]
