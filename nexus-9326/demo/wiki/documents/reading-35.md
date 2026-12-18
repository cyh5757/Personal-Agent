---
name: reading-35
description: "The state of human-centered NLP technology for fact-checking"
---

# The state of human-centered NLP technology for fact-checking

Anubrata Das, Houjiang Liu, Venelin Kovatchev, Matthew Lease (2022) · https://arxiv.org/abs/2301.03056

arXiv v1 · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성

## 방법
사실검증용 NLP 기술을 다룬 문헌고찰로, 파이프라인·데이터셋·모델링·설명가능성·사람-기계 협업을 정리하고, attention 기반 설명의 위치를 개관한다.

## 논지
이 논문은 fact-checking 맥락에서 attention 기반 해석을 포함한 설명 방법이 유용할 수는 있지만, 실제 적용과 신뢰성은 제한적이므로 인간 참여형 설계와 인간이 이해할 수 있는 설명이 필요하다고 본다. 특히 설명은 사용자용이어야 하며, faithfulness와 utility를 따로 검토해야 한다고 주장한다.

## 근거 · 12쪽
attention-based intelligibility가 사실검증에서 널리 쓰이지만, 저자들은 이를 신뢰할 수 있는 해석 수단으로 단정하지 않고 여러 형태의 attention 설명 사례만 정리한다.

https://arxiv.org/pdf/2301.03056#page=12

## 근거 · 13쪽
저자들은 fact-checking용 intelligible 방법이 아직 초기 단계라고 한계지으며, 기존 방법들이 원하는 설명 기준을 충분히 만족하지 못한다고 평가한다.

https://arxiv.org/pdf/2301.03056#page=13

## 근거 · 18쪽
저자는 복잡한 주장 분해를 위해 최근 NLP가 질의응답식 sub-question 생성으로 이 과정을 모사한다고 정리하지만, 이 작업은 전문 fact-checker 수준의 능력을 대체하기 어렵고 주로 증거검색을 돕는 보조 수단이라고 본다.

https://arxiv.org/pdf/2301.03056#page=18

## 근거 · 23쪽
저자는 최신 변환기/대규모 언어모델이 여러 작업에서 정확도를 높였지만, FEVER나 CLEF 같은 기존 벤치마크의 최고 성능 모델도 실제 배포에는 아직 준비되지 않았다고 평가한다.

https://arxiv.org/pdf/2301.03056#page=23

## 서지와 논증 관계
[[work-w4312158082]]

- [[relation-19]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-74]] · 검토 동의 · 문헌 소개 → [[work-w2934842096]]
- [[relation-87]] · 판단 유보 · 문헌 소개 → [[work-w4285175926]]
- [[relation-202]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-203]] · 판단 유보 · 판단 유보 → [[work-w3115320986]]
- [[relation-204]] · 검토 동의 · 조건 한정 → [[work-w3021385998]]

## 한계
실무용으로는 기존 벤치마크의 최고 성능 모델도 아직 충분하지 않으며, 도메인별 검증 도구는 유용하지만 불완전하고 복잡한 주장 전체를 단독으로 처리하기에는 부족하다고 한계가 제시된다. 또 사실검증 시스템을 평가할 때는 claim의 사전 검증 여부나 난이도 같은 속성을 통제해야 한다고 밝힌다(블록 148-149, 162-163, 180-183).

[[argument]]
