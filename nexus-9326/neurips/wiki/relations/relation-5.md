---
name: relation-5
description: "지지 · 판단 유보 · 색인 #8 → #1"
---

# 지지 · 판단 유보 · 색인 #8 → #1

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 비순환·비합성곱 설계가 기계번역에서 더 좋은 품질과 병렬성, 짧은 학습 시간을 낳았다고 직접 말한다. 오른쪽도 같은 핵심 주장(순환 없이 attention만 사용, 번역 성능 향상, 병렬화 및 학습 시간 절감)을 제시하므로 정밀한 수준에서 서로 지지한다. 다만 왼쪽은 두 번역 과제와 학습 비용을, 오른쪽은 개념적 설계와 성능 요약을 강조한다.

## 논증을 제시한 글 · [[reading-6]]
Swin Transformer: Hierarchical Vision Transformer using Shifted Windows

순환과 합성곱 없이 attention만으로 만든 Transformer가 번역 과제에서 더 나은 품질을 보이면서, 더 병렬화 가능하고 학습 시간이 크게 줄었다.

1쪽 · https://arxiv.org/pdf/2103.14030#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 순환과 합성곱을 완전히 배제한 채 attention만으로 구성되며, 번역에서 우수한 품질과 더 높은 병렬성, 더 적은 학습 시간을 제공한다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
두 문헌 모두 순환 구조를 쓰지 않는 attention 기반 아키텍처가 병렬성 및 효율을 높인다는 같은 핵심 주장에 대한 독립적 근거를 제시하지만, 하나는 비전용 shifted window 효율화이고 다른 하나는 기계번역용 Transformer의 설계와 실험 결과이므로 직접적인 같은 증거라기보다 같은 질문에 대한 보강적 증거이다.

제시된 연결은 ‘supports’로 보기 어렵습니다. 목표 문헌은 순환·합성곱을 배제한 attention 기반 Transformer와 기계번역 성능/병렬성 향상을 직접 주장하지만, 출처 문헌은 비전용 Swin Transformer의 shifted windows가 self-attention을 창 내부로 제한해 효율을 높인다는 내용일 뿐, 번역이나 ‘순환 구조 없이 attention만으로 구성된 Transformer’에 대한 독립적 근거를 제공하지 않습니다. 따라서 두 문헌은 같은 정밀 주장에 대한 독립 증거로 정렬되지 않습니다.

## 독립 검토
왼쪽은 비전 Transformer(Swin)로, 순환·합성곱 배제나 번역 병렬성/학습시간에 대한 근거가 아니라 이미지 과제의 효율성과 성능을 말한다. 오른쪽만 번역에서 attention-only, 비순환·비합성곱, 병렬성, 학습 시간 절감을 직접 주장하므로 같은 정밀한 결론을 양쪽이 지지한다고 볼 수 없다.

## 남은 반론
비교의 경계는 과제와 주장 수준이다. 왼쪽은 vision backbone의 계층적 shifted window 설계에 관한 것이어서, 번역에서의 attention-only 이점이나 후속 조건·한계를 직접 뒷받침하지 않는다.

[[argument]] · [[escalations]]
