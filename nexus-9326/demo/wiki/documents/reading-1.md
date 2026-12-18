---
name: reading-1
description: "Attention is not not Explanation"
---

# Attention is not not Explanation

Sarah Wiegreffe, Yuval Pinter (2019) · https://aclanthology.org/D19-1002/

ACL Anthology · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-8]] 조건부 검증

## 방법
LSTM 분류기에서 attention을 대상으로 네 가지 검증을 수행했다: uniform attention 기준선, 여러 random seed로 본 분산 비교, 고정 가중치를 쓰는 진단용 MLP, 그리고 base model의 예측과 attention 분포의 거리를 함께 최적화하는 adversarial attention 학습이다(블록 3, 10-11, 29-45).

## 논지
attention은 정의와 검증 조건에 따라 설명이 될 수도 있고 아닐 수도 있으며, Jain과 Wallace의 per-instance adversarial 실험만으로 attention의 설명 가능성을 일반적으로 부정할 수 없다고 주장한다. 저자들은 일부 데이터셋에서는 uniform attention도 성능 저하가 거의 없고, 반대로 다른 데이터셋에서는 학습된 attention이 진단용 MLP에서 유의미하게 더 잘 작동해 attention이 토큰 중요도에 대한 정보는 담고 있다고 본다(블록 3, 30-39, 59-60).

## 근거 · 11쪽
초록에서 이 논문은 attention이 설명이냐의 문제를 정의 의존적 질문으로 재규정하고, uniform baseline·seed 분산·고정 MLP·consistent adversarial training의 네 실험을 제안한다고 밝힌다.

https://aclanthology.org/D19-1002.pdf#page=1

## 근거 · 12쪽
결론 부분에서 일부 데이터셋에서 adversarial attention은 찾을 수 있었지만, 이는 faithful 설명에 대한 일반적 반박이 아니며, 저자들은 자신들의 실험이 attention의 유용성을 점검하는 도구일 뿐이라고 한정한다.

https://aclanthology.org/D19-1002.pdf#page=2

## 서지와 논증 관계
[[work-w2968210605]]

- [[relation-1]] · 판단 유보 · 문헌 소개 → [[work-w1514535095]]
- [[relation-2]] · 판단 유보 · 반박 → [[work-w2064675550]]
- [[relation-3]] · 판단 유보 · 반박 → [[work-w2113459411]]
- [[relation-4]] · 판단 유보 · 반박 → [[work-w2118463056]]
- [[relation-5]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-6]] · 판단 유보 · 판단 유보 → [[work-w2171469118]]
- [[relation-7]] · 판단 유보 · 판단 유보 ← [[work-w3187418919]]
- [[relation-8]] · 판단 유보 · 판단 유보 ← [[work-w3098267758]]
- [[relation-9]] · 검토 동의 · 문헌 소개 ← [[work-w3006881356]]
- [[relation-10]] · 판단 유보 · 반박 ← [[work-w3022265721]]
- [[relation-11]] · 판단 유보 · 판단 유보 ← [[work-w3117576675]]
- [[relation-12]] · 검토 동의 · 반박 → [[work-w2934842096]]
- [[relation-13]] · 검토 동의 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-14]] · 판단 유보 · 판단 유보 ← [[work-w3138698537]]
- [[relation-15]] · 판단 유보 · 판단 유보 ← [[work-w3125508822]]
- [[relation-16]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-17]] · 판단 유보 · 반박 ← [[work-w7152006522]]
- [[relation-18]] · 판단 유보 · 반박 ← [[work-w4387946951]]
- [[relation-19]] · 판단 유보 · 판단 유보 ← [[work-w4312158082]]
- [[relation-117]] · 판단 유보 · 문헌 소개 ← [[work-w3115320986]]
- [[relation-118]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-119]] · 판단 유보 · 판단 유보 → [[work-w2977162702]]
- [[relation-171]] · 판단 유보 · 판단 유보 → [[work-w1983870751]]

## 한계
저자 스스로도 adversarial distribution은 일부 분류 과제에서 실제로 찾을 수 있지만, 그 결론은 설명 가능성의 정의가 faithful인지 plausible인지에 달려 있으며, 자기들의 실험은 인간 평가를 포함하지 않는 functionally-grounded proxy 평가에 그친다고 한정한다. 또한 non-contextual MLP에서는 adversarial weights가 대체로 유용한 가이드가 되지 못했고, 다른 언어·과제·인간평가는 미래 과제로 남겼다(블록 43-46, 58-61).

[[argument]]
