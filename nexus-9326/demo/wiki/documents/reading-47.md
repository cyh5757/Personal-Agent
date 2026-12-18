---
name: reading-47
description: "Causally Grounded Mechanistic Interpretability for LLMs with Faithful Natural-Language Explanations"
---

# Causally Grounded Mechanistic Interpretability for LLMs with Faithful Natural-Language Explanations

Ajay Pravin Mahale (2026) · https://arxiv.org/abs/2603.09988

arXiv v1 · [[category-5]] 인과·개입 분석 · [[concept-3]] 충실성 · [[concept-5]] 인과성 · [[concept-6]] 개입 · [[concept-2]] 설명성

## 방법
IOI 과제의 GPT-2 Small에서 activation patching으로 중요 attention head를 고르고, 그 결과를 템플릿/LLM 기반 자연어 설명으로 바꾼 뒤, ERASER식 sufficiency·comprehensiveness·F1로 설명의 충실성을 평가했다.

## 논지
이 논문은 attention 가중치나 고수준 설명만으로는 충분하지 않고, 인과적으로 중요한 head를 기반으로 만든 자연어 설명이 더 충실하다고 주장한다. 특히 IOI에서 6개 head가 로그잇 차이의 61.4%를 설명하고, 설명은 sufficiency는 100%지만 comprehensiveness는 22%에 그쳐 backup mechanism이 남아 있음을 보여 준다.

## 근거 · 1쪽
초록에서 저자는 activation patching으로 causally important attention heads를 찾고, 템플릿과 LLM 기반 설명을 만들며, ERASER 스타일 지표로 circuit-level faithfulness를 평가하는 파이프라인을 제안한다고 밝힌다.

https://arxiv.org/pdf/2603.09988#page=1

## 근거 · 3쪽
결과 절에서는 6개 head가 로그잇 차이의 61.4%를 차지하고, 제안한 설명 방식이 sufficiency 100%와 comprehensiveness 22%를 보였다고 보고해, 설명은 충분하지만 필요조건까지는 포착하지 못한다고 해석한다.

https://arxiv.org/pdf/2603.09988#page=3

## 서지와 논증 관계
[[work-w7135020037]]

- [[relation-109]] · 판단 유보 · 반박 → [[work-w3030406438]]
- [[relation-172]] · 판단 유보 · 판단 유보 → [[work-w1988541692]]
- [[relation-185]] · 판단 유보 · 판단 유보 → [[work-w4389518250]]
- [[relation-186]] · 판단 유보 · 판단 유보 → [[work-w4387946951]]

## 한계
한 가지 과제(IOI)와 한 모델(GPT-2 Small)에만 적용했고, 인간 평가가 없으며, 고정된 상위 6개 head 선택에 의존한다. 또한 50개 프롬프트 규모라 일반화에는 한계가 있고, confidence와 faithfulness의 상관도 거의 없다(r = 0.009).

[[argument]]
