---
name: relation-202
description: "판단 유보 · 판단 유보 · 색인 #34 → #37"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #37

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

attention 기반 설명은 단독으로는 충실한 설명이 아닐 수 있어 보완적 해석이나 개입 기반 분석이 더 신뢰할 수 있다.

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-35]]
The state of human-centered NLP technology for fact-checking

fact-checking에서도 attention 기반 설명은 널리 쓰이지만 신뢰성에 논쟁이 있고, 실제 설명으로는 한계가 있어 인간이 검토할 수 있는 형태의 설명과 보조가 필요하다.

12쪽 · https://arxiv.org/pdf/2301.03056#page=12

## 최초 제안과 이견 · 지지
둘 다 attention weight를 해석 도구로 보되 그것만으로 충분한 설명이라고 보지 않는다. 좌측은 Transformer 해석 문헌을 종합하며 raw attention은 불충실할 수 있고 value/거리/rollout/개입 같은 대안이 더 나은 해석을 줄 수 있다고 정리한다. 우측은 fact-checking 문헌고찰에서 attention 기반 intelligibility가 널리 쓰이지만 신뢰성에 대한 논쟁이 있으며 실제 적용에서는 한계가 있어 인간 참여형 설명이 필요하다고 본다. 공통으로 도출되는 좁은 명제는 attention 기반 설명은 유용한 신호일 수 있으나 단독 신뢰 가능한 최종 설명으로 일반화되기 어렵다는 점이다.

좌측은 Transformer 해석에서 raw attention이 불충실할 수 있고 value/거리/rollout 같은 대안이 더 나은 입력 기여 추정을 준다고 정리한다. 우측은 fact-checking에서 attention 기반 설명이 널리 쓰이지만 신뢰성 논쟁이 있어 한계가 있다고 말한다. 두 텍스트 모두 attention을 단독 최종 설명으로 보기 어렵고 보완적 해석이 필요하다는 좁은 명제를 직접 지지한다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
