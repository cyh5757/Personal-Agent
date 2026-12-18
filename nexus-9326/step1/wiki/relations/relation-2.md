---
name: relation-2
description: "지지 · 검토 동의 · 색인 #15 → #1"
---

# 지지 · 검토 동의 · 색인 #15 → #1

비교 대상으로 고른 이유 · 직접 인용

두 문단 모두 attention 기반 번역 모델에서 순차적 연산을 제거해 병렬성과 학습 효율을 높인다는 같은 핵심 주장에 대해, 한쪽은 병렬화된 Transformer로 학습 시간을 줄인다고, 다른 쪽은 recurrence와 convolution을 없앤 Transformer가 더 병렬적이고 학습 시간이 크게 줄었다고 말한다. 범위는 번역 과제와 attention 기반 모델에 한정된다.

## 논증을 제시한 글 · [[reading-3]]
Parallel Attention Mechanisms in Neural Machine Translation

순차 연산을 더 제거해 학습 시간을 줄이고 병렬화를 높이는 방향으로 번역 모델을 개선하려는 제안이다.

1쪽 · https://arxiv.org/pdf/1810.12427#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

순환과 합성곱을 완전히 없앤 순수 attention 기반 구조를 제안하며, 더 병렬화 가능하고 학습 시간이 훨씬 적게 든다고 보고한다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 독립 검토
두 문단은 모두 기계번역에서 순차 연산을 줄이고 학습 병렬성을 높이려는 attention 기반 구조를 다룬다. 왼쪽 문단은 기존 attention 중심 인코더-디코더에서 더 많은 순차 연산을 제거해 학습 시간을 줄이겠다는 제안이고, 오른쪽 문단은 recurrence와 convolution을 완전히 배제한 Transformer가 더 병렬화 가능하고 학습 시간이 크게 줄었다고 보고한다. 따라서 왼쪽의 제안은 오른쪽의 핵심 결과에 대한 같은 방향의 독립적 근거로 볼 수 있다.

## 남은 반론
다만 왼쪽 문단은 ‘제안(propose)’ 수준이며, 완전한 순수 attention 구조를 실제로 입증한 결과가 아니다. 또한 오른쪽의 성능·속도 개선은 두 번역 과제의 실험 결과에 근거한 것이므로, 왼쪽 문단과는 방법/증거의 강도가 다르다.

[[argument]] · [[escalations]]
