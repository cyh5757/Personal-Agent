---
name: reading-23
description: "Towards Transparent and Explainable Attention Models"
---

# Towards Transparent and Explainable Attention Models

Akash Kumar Mohankumar, Preksha Nema, Sharan Narasimhan, Mitesh M. Khapra, Balaji Vasan Srinivasan, Balaraman Ravindran (2020) · https://aclanthology.org/2020.acl-main.387/

ACL Anthology · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-4]] 개연성 · [[concept-10]] 해석가능성

## 방법
LSTM 기반 attention 모델에서 hidden state의 conicity를 정의해 분석하고, hidden state를 직교화하거나 다양성 손실을 추가해 학습한 뒤, attention permutation, hidden state 삭제, rationale 비교, gradient/ integrated gradients 상관, POS 태그 분포, 인간평가로 설명 품질을 검증했다.

## 논지
기존 vanilla LSTM attention은 hidden state가 서로 매우 비슷해서 attention 가중치가 예측의 충실한 설명도, 인간이 이해 가능한 설명도 되기 어렵다. hidden state 다양성을 강제하면 attention이 더 중요한 단어를 가리키고 permutation에도 민감해져 더 투명하고 설명 가능한 설명이 된다.

## 근거 · 4206쪽
저자는 LSTM hidden representation이 서로 비슷해져(conicity가 높아져) attention 가중치가 충실한 설명이 아니며, random permutation을 해도 예측이 거의 안 바뀔 수 있다고 문제를 제기한다.

https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 근거 · 4210쪽
저자는 diversity 손실을 추가해 hidden state conicity를 낮추는 학습 목표를 제안하고, 그 결과 attention이 모델 예측 확률과 함께 학습되면서 더 투명한 설명을 제공한다고 정의한다.

https://aclanthology.org/2020.acl-main.387.pdf#page=5

## 서지와 논증 관계
[[work-w3021385998]]

- [[relation-16]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-37]] · 판단 유보 · 판단 유보 → [[work-w2113459411]]
- [[relation-48]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-67]] · 판단 유보 · 반박 → [[work-w2934842096]]
- [[relation-75]] · 검토 동의 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-94]] · 판단 유보 · 문헌 소개 → [[work-w1525961042]]
- [[relation-95]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]
- [[relation-96]] · 판단 유보 · 판단 유보 → [[work-w1840435438]]
- [[relation-98]] · 검토 동의 · 관점 차이 ← [[work-w7152006522]]
- [[relation-99]] · 판단 유보 · 판단 유보 → [[work-w2253795368]]
- [[relation-135]] · 판단 유보 · 판단 유보 ← [[work-w4226082499]]
- [[relation-150]] · 판단 유보 · 판단 유보 → [[work-w2282821441]]
- [[relation-154]] · 판단 유보 · 판단 유보 ← [[work-w4403344704]]
- [[relation-180]] · 판단 유보 · 문헌 소개 → [[work-w3092292656]]
- [[relation-200]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-201]] · 판단 유보 · 판단 유보 → [[work-w3037620288]]
- [[relation-204]] · 검토 동의 · 조건 한정 ← [[work-w4312158082]]

## 한계
주장은 LSTM 기반 인코더와 다수의 특정 NLP 데이터셋에 대한 경험적 결과에 한정된다. 저자도 future work에서 더 복잡한 모델과 downstream task로의 확장을 남겼다.

[[argument]]
