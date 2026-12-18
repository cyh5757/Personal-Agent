---
name: relation-151
description: "판단 유보 · 판단 유보 · 색인 #34 → #51"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #51

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 반박, 설명성

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

attention 가중치만으로는 모델 결정의 충분한 설명이 아니며, 보완적 분석이 필요하다

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-46]]
Confronting Abusive Language Online: A Survey from the Ethical and Human Rights Perspective

attention 메커니즘이 일부 단서는 주지만, 그것만으로 모델 결정의 의미 있는 설명이라고 볼 수는 없다

19쪽 · https://arxiv.org/pdf/2012.12305#page=19

## 최초 제안과 이견 · 지지
공통으로 확인되는 좁은 명제는 attention 가중치/메커니즘이 단독 설명으로는 불충분하다는 점이다. 왼쪽은 Transformer 해석 프라이머에서 attention weight의 한계를 소개하고, 값 벡터·거리·rollout·개입 같은 대체/보완 기법을 통해 더 신뢰할 수 있는 입력 기여나 원인 분석을 해야 한다고 정리한다. 오른쪽은 유해언어 탐지 서베이에서 attention을 이용한 abusive part 식별 사례를 소개한 뒤, 이런 메커니즘이 의미 있는 설명인지 불분명하다고 비판한다. 두 글 모두 attention을 참고 신호로는 보지만 설명의 충분조건으로 보지 않는다는 공통 결론을 지지한다.

두 글 모두 attention이 유용한 단서일 수는 있어도 단독으로는 충분한 설명이 아니라고 직접 말한다. 왼쪽은 attention weight의 불충분성을 지적하고 대체·보완적 기법을 제시하며, 오른쪽은 유해 부분 식별에 attention을 쓰지만 의미 있는 설명인지 불분명하다고 평가한다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
