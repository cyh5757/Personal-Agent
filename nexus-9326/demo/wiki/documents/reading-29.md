---
name: reading-29
description: "From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification"
---

# From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

André F. T. Martins, Ramón Fernández Astudillo (2016) · https://arxiv.org/abs/1602.02068

arXiv v2 · [[category-4]] 검증 방법론 · [[concept-1]] attention 가중치 · [[concept-10]] 해석가능성 · [[concept-2]] 설명성 · [[concept-3]] 충실성

## 방법
스파스맥(sparsemax) 변환과 그에 맞는 손실함수를 새로 정의한 뒤, 이 변환의 닫힌형 해와 자코비안, 스파스맥 손실의 성질을 유도하고, 다중라벨 분류·라벨 비율 추정·자연어 추론에서 소프트맥스/로지스틱과 비교 실험했다. 핵심 계산은 입력을 단체(simplex)로 직교투영하는 형태로 sparsemax를 정의하고, 전파에 필요한 자코비안을 효율적으로 계산하는 것이다.

## 논지
소프트맥스 대신 sparsemax를 쓰면 일부 출력 확률을 정확히 0으로 만들 수 있어 더 선택적인 attention과 다중라벨 예측이 가능하며, 손실도 매끈하고 볼록한 형태로 만들 수 있다. 실험에서는 다중라벨 분류와 자연어 추론에서 성능이 소프트맥스와 비슷하거나 약간 더 좋고, attention이 더 압축적이고 해석 가능한 선택을 보였다.

## 근거 · 1쪽
초록에서 sparsemax를 소프트맥스의 대안 활성함수로 제안하고, 희소한 확률을 출력하며 역전파 가능한 자코비안과 새 손실을 유도했다고 밝힌다. 또한 다중라벨 분류와 attention 기반 자연어 추론에서 유망한 결과를 얻었고, 후자는 소프트맥스와 비슷한 성능이지만 더 선택적이고 더 압축적인 attention을 보였다고 요약한다.

https://arxiv.org/pdf/1602.02068#page=1

## 근거 · 9쪽
결론에서 sparsemax의 장점으로 희소한 확률분포와 닫힌형 자코비안, 매끈하고 볼록한 sparsemax loss를 다시 정리하면서, 단점으로는 정렬 또는 선형 선택 알고리즘이 필요해 소프트맥스보다 GPU 친화적이지 않을 수 있다고 명시한다.

https://arxiv.org/pdf/1602.02068#page=9

## 서지와 논증 관계
[[work-w2253795368]]

- [[relation-31]] · 판단 유보 · 판단 유보 → [[work-w1514535095]]
- [[relation-50]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-71]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-81]] · 판단 유보 · 판단 유보 ← [[work-w4285175926]]
- [[relation-99]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-146]] · 판단 유보 · 판단 유보 → [[work-w1902237438]]
- [[relation-147]] · 판단 유보 · 판단 유보 ← [[work-w3138698537]]
- [[relation-148]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]
- [[relation-193]] · 판단 유보 · 판단 유보 → [[work-w2113459411]]

## 한계
소프트맥스보다 GPU 친화성이 떨어질 수 있고, 정렬이나 선형 선택이 필요하다고 본다. 또한 attention이 더 선택적으로 보이더라도, 이 논문 자체는 설명의 인과적 정당성 여부를 검증하는 것이 아니라 sparse한 분포와 성능·해석가능성의 상관을 보이는 데 그친다.

[[argument]]
