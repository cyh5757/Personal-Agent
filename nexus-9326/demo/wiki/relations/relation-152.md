---
name: relation-152
description: "판단 유보 · 판단 유보 · 색인 #34 → #11"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #11

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

attention 가중치만으로는 모델 동작을 충분히 설명하기 어렵고, 값 벡터·거리·rollout 같은 보완적 입력 기여 추정이나 개입 기반 방법이 더 유용할 수 있다

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-10]]
A Primer in BERTology: What We Know About How BERT Works

self-attention 가중치는 일부 단서를 주지만, 단일 헤드의 패턴만으로는 예측 과정을 완전히 설명할 수 없고 비선형 변환과 다중 헤드의 중복 때문에 해석에 한계가 있다

5쪽 · https://arxiv.org/pdf/2002.12327#page=5

## 최초 제안과 이견 · 지지
둘 다 self-attention 해석의 한계를 지적하며, attention 단독보다 더 넓은 네트워크 수준의 분석이 필요하다는 같은 취지의 결론을 낸다. 왼쪽은 Transformer 프라이머로서 입력 기여 추정의 대안들(value-weighted vector, distance, rollout, causal intervention)을 소개하며 attention weight의 비충실성을 정리하고, 오른쪽은 BERTology 서베이에서 attention 시각화가 결정적 증거가 아니며 여러 헤드와 비선형성 때문에 전체 설명이 되지 않는다고 본다. 다만 두 글 모두 개별 머리의 주의 패턴을 '설명 전체'로 일반화할 수 없다는 좁은 명제를 공유한다.

두 글 모두 self-attention 가중치의 해석 한계를 지적하는 동일한 수준의 결론을 직접 제시한다. 왼쪽은 attention weight가 비충실하다고 하며 대체 입력 기여 추정과 rollout 같은 보완법을 소개하고, 오른쪽은 개별 head 패턴이 전체 그림이 아니며 시각화가 결정적 증거가 아니라고 말해 같은 취지를 뒷받침한다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
