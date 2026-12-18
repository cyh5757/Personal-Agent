---
name: relation-200
description: "판단 유보 · 판단 유보 · 색인 #34 → #25"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #25

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성

두 문헌 모두 어텐션을 설명가능성의 맥락에서 다루지만, 한쪽은 후속 대안 방법들을 개괄하는 서술이고 다른 쪽은 특정 LSTM 설정에서 어텐션이 설명이 될 수 없다고 논증하는 주장이라 동일한 정밀 주장으로 정렬되지 않는다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

어텐션 가중치 대신 다른 중간 토큰 기여도 방법과 attention rollout 같은 집계 기법을 소개하며, 어텐션 기반 설명의 한계를 우회하는 대안들을 제안한다.

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-23]]
Towards Transparent and Explainable Attention Models

어텐션 분포는 충실한 설명이 될 수 있으나, LSTM 인코더에서는 높은 conicity 때문에 현재의 어텐션 메커니즘이 충실하거나 그럴듯한 설명을 제공하지 못한다고 주장한다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 독립 검토
두 문헌은 모두 attention 해석 가능성을 다루지만, 제시된 인용만으로는 동일한 정밀 주장에 대한 직접 대응으로 정렬되지 않습니다. 상위 문헌은 Transformer 계열에서 attention 가중치 대신 intermediate token attribution과 attention rollout 같은 대안들을 소개하는 개괄적 서술이고, 하위 문헌은 LSTM 인코더에서 high conicity 때문에 attention 가중치가 faithful/plausible 설명이 될 수 없다고 주장하는 특정 반례 제시입니다. 따라서 한쪽의 대안 제안이 다른 쪽의 ‘attention이 설명이 될 수 있다’는 주장에 대한 직접 반박이라고 볼 근거는 없습니다.

## 남은 반론
가장 큰 한계는 source 쪽이 특정 저작의 직접적 반박이나 동일한 실증 질문을 다루지 않고, Transformer 설명 방법의 대안들을 나열하는 수준이라는 점입니다. 또한 target 인용은 초록 일부만 제공되어 JAIN & WALLACE 전제에 대한 직접 반박인지, 단지 LSTM 설정 한정의 부정인지 확정하기 어렵습니다.

[[argument]] · [[escalations]]
