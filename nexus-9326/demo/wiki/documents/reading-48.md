---
name: reading-48
description: "Rigorously Assessing Natural Language Explanations of Neurons"
---

# Rigorously Assessing Natural Language Explanations of Neurons

Jing Huang, Atticus Geiger, Karel D’Oosterlinck, Zhengxuan Wu, Christopher Potts (2023) · https://aclanthology.org/2023.blackboxnlp-1.24/

ACL Anthology · [[category-4]] 검증 방법론 · [[concept-3]] 충실성 · [[concept-6]] 개입 · [[concept-8]] 조건부 검증 · [[concept-5]] 인과성

## 방법
원자적 뉴런 설명을 대상으로, 관찰 모드와 개입 모드의 두 축으로 자연어 설명의 충실성을 평가한다. 관찰 모드에서는 설명이 지시하는 문자열 집합과 뉴런 활성의 정합성을 정밀도·재현율·F1로 측정하고, 개입 모드에서는 지정한 개념이 들어간 입력쌍에 대해 뉴런 값 교체(interchange intervention)를 수행해 출력이 기대대로 바뀌는지 IIA로 측정한다. 또한 GPT-4가 생성한 설명을 GPT-2 XL의 300개 뉴런에 적용해 대규모로 감사했다.

## 논지
이 논문은 GPT-4가 생성한 뉴런 자연어 설명이 겉보기 점수와 달리 실제 뉴런 활성 및 인과적 효과와는 잘 맞지 않는다고 주장한다. 관찰 평가에서 top 점수 설명들조차 F1이 약 0.6 수준에 그쳤고, 개입 평가에서도 GPT-4 설명은 무작위 선택과 비슷한 수준이어서 설명의 신뢰성이 낮다고 결론낸다.

## 근거 · 317쪽
저자들은 관찰 모드와 개입 모드라는 두 방식으로 뉴런에 대한 자연어 설명의 충실성을 평가하고, GPT-4 설명의 오류율이 높고 인과 효력이 거의 없다고 보고한다.

https://aclanthology.org/2023.blackboxnlp-1.24.pdf#page=1

## 근거 · 325쪽
저자들은 결론과 한계에서, 자연어 설명과 개별 뉴런 중심 분석에는 근본적 제약이 있으며 GPT-2 XL 기반 결과를 다른 아키텍처로 직접 확장하면 안 된다고 적는다.

https://aclanthology.org/2023.blackboxnlp-1.24.pdf#page=9

## 서지와 논증 관계
[[work-w4389518250]]

- [[relation-110]] · 판단 유보 · 판단 유보 → [[work-w3030406438]]
- [[relation-126]] · 판단 유보 · 판단 유보 → [[work-w1840435438]]
- [[relation-185]] · 판단 유보 · 판단 유보 ← [[work-w7135020037]]
- [[relation-187]] · 판단 유보 · 판단 유보 ← [[work-w7133241667]]

## 한계
저자들은 분석이 사전학습된 GPT-2 XL의 MLP 뉴런에 주로 국한되며, 다른 Transformer 변형이나 새로운 아키텍처에는 결과를 그대로 일반화할 수 없다고 밝힌다. 또 자연어 설명의 모호성과 개별 뉴런 수준 분석의 한계를 인정하며, 더 구조화된 형식이나 여러 뉴런의 집합을 보는 접근이 필요하다고 말한다.

[[argument]]
