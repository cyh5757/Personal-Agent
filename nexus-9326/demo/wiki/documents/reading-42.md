---
name: reading-42
description: "LEACE: Perfect linear concept erasure in closed form"
---

# LEACE: Perfect linear concept erasure in closed form

Nora Belrose, David Schneider-Joseph, Shauli Ravfogel, Ryan Cotterell, Edward Raff, Stella Biderman (2023) · https://arxiv.org/abs/2306.03819

arXiv v4 · [[category-5]] 인과·개입 분석 · [[concept-6]] 개입 · [[concept-5]] 인과성 · [[concept-14]] 내부표상 · [[concept-3]] 충실성

## 방법
선형 분류기가 개념을 감지하지 못하도록 하는 LEACE의 닫힌형 해를 유도하고, 이를 각 층에 순차 적용하는 concept scrubbing으로 대형 언어모델의 내부표상에서 목표 개념을 지운다.

## 논지
이 논문은 클래스별 평균이 모두 같으면 선형 guardedness가 성립하고, 이에 따라 LEACE가 선형 분류기 기준으로 개념 정보를 제거하면서도 원표상과의 평균제곱거리도 최소화하는 최적 편집이라고 보인다. 또한 이 변환을 층별로 반복 적용하면 BERT와 LLaMA/Pythia 같은 모델에서 성별 정보나 품사 정보를 비교적 적은 손상으로 지울 수 있다고 주장한다.

## 근거 · 1쪽
초록에서 LEACE를 개념 제거의 닫힌형 방법으로 소개하며, 선형 분류기가 개념을 감지하지 못하게 하면서도 임베딩 변화는 최소화한다고 주장한다.

https://arxiv.org/pdf/2306.03819#page=1

## 근거 · 10쪽
실험에서 무작위 부분공간 제거는 언어모델 성능에 거의 영향이 없지만, LEACE로 품사 정보를 지우면 perplexity가 크게 증가해 개념(scrubbing) 효과가 있다고 해석한다. 그러나 이 절은 선형 개념 제거에 한정된 해석이며, 저자들은 더 좁은 개념과 행동 지표 검증이 필요하다고 한계로 든다.

https://arxiv.org/pdf/2306.03819#page=10

## 서지와 논증 관계
[[work-w7133241667]]

- [[relation-104]] · 판단 유보 · 판단 유보 → [[work-w3030406438]]
- [[relation-129]] · 판단 유보 · 판단 유보 ← [[work-w4387355345]]
- [[relation-157]] · 판단 유보 · 판단 유보 ← [[work-w4386794314]]
- [[relation-175]] · 판단 유보 · 판단 유보 ← [[work-w4387946951]]
- [[relation-176]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]
- [[relation-187]] · 판단 유보 · 판단 유보 → [[work-w4389518250]]

## 한계
저자들은 선형 개념 제거에 초점을 맞췄고, 더 좁은 개념이나 행동적 지표로의 검증이 필요하다고 밝힌다. 또한 gradient-based 최적화가 제약을 우회할 가능성, 그리고 비선형 적대자가 정보를 복원할 가능성은 아직 불확실하다고 적는다.

[[argument]]
