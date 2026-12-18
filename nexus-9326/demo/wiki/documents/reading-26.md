---
name: reading-26
description: "Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models."
---

# Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

Christopher Grimsley, Elijah Mayfield, Julia R. S. Bursten (2020) · https://aclanthology.org/2020.lrec-1.220.pdf

ACL Anthology · [[category-5]] 인과·개입 분석 · [[concept-1]] attention 가중치 · [[concept-5]] 인과성 · [[concept-6]] 개입 · [[concept-7]] 반박

## 방법
주의 가중치를 설명으로 쓰는 기존 연구를 철학의 interventionist causal explanation 틀로 재해석하고, Jain & Wallace와 Serrano & Smith의 조작 가능성 실험을 비판적으로 검토한 뒤, Wiegreffe & Pinter의 반례를 함께 비교한다. 핵심은 attention 가중치 조작이 다른 변수들을 고정한 채로 이루어지는지, 즉 surgical intervention 조건을 충족하는지 따지는 방식이다.

## 논지
저자들은 attention 층을 바꿔도 예측이 유지되는 사례가 있어 attention만으로는 인과적 설명을 성립시킬 수 없다고 본다. 따라서 attention weights alone cannot be used as causal explanations for model behavior라는 결론을 내리며, 이런 경우 NLP 설명은 인과가 아니라 비인과적 설명 틀에 기대야 한다고 주장한다.

## 근거 · 1780쪽
초록에서 저자들은 attention 층을 통한 설명의 한계를 검토하고, attention으로부터 인과적 설명을 얻는 것은 불가능하다고 명시하며, 대신 비인과적 추론 틀을 소개한다고 요약한다.

https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 근거 · 1786쪽
결론부에서 저자들은 주의 가중치만으로 모델 행동의 인과적 설명을 만들 수 없다고 단정하고, 인과적 설명을 원하면 모든 관련 변수를 외삽·고정할 수 있어야 하는데 현대 NLP 네트워크는 그 조건을 충족하지 못한다고 주장한다.

https://aclanthology.org/2020.lrec-1.220.pdf#page=7

## 서지와 논증 관계
[[work-w3030406438]]

- [[relation-70]] · 검토 동의 · 지지 → [[work-w2934842096]]
- [[relation-78]] · 검토 동의 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-100]] · 검토 동의 · 문헌 소개 → [[work-w243674950]]
- [[relation-101]] · 판단 유보 · 판단 유보 → [[work-w1746111881]]
- [[relation-102]] · 판단 유보 · 판단 유보 → [[work-w1983870751]]
- [[relation-103]] · 검토 동의 · 문헌 소개 → [[work-w1988541692]]
- [[relation-104]] · 판단 유보 · 판단 유보 ← [[work-w7133241667]]
- [[relation-105]] · 검토 동의 · 문헌 소개 ← [[work-w3037620288]]
- [[relation-106]] · 검토 동의 · 문헌 소개 ← [[work-w3092292656]]
- [[relation-107]] · 판단 유보 · 문헌 소개 ← [[work-w4225323865]]
- [[relation-108]] · 판단 유보 · 반박 ← [[work-w3115320986]]
- [[relation-109]] · 판단 유보 · 반박 ← [[work-w7135020037]]
- [[relation-110]] · 판단 유보 · 판단 유보 ← [[work-w4389518250]]
- [[relation-111]] · 판단 유보 · 판단 유보 → [[work-w2977162702]]
- [[relation-139]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]
- [[relation-140]] · 판단 유보 · 관점 차이 ← [[work-w4387946951]]
- [[relation-141]] · 판단 유보 · 판단 유보 ← [[work-w4386794314]]
- [[relation-156]] · 판단 유보 · 판단 유보 ← [[work-w4403344704]]

## 한계
이 논의는 에피스테몰로지 중심이라 알고리즘의 공정성이나 윤리적 타당성을 직접 다루지 않는다. 또한 저자들 스스로도 Wiegreffe & Pinter가 제시한 조건부 반례처럼, task가 너무 쉽거나 나머지 모델을 고정한 분석에서는 attention의 의미가 달라질 수 있음을 인정한다.

[[argument]]
