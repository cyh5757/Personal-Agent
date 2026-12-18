---
name: relation-9
description: "판단 유보 · 판단 유보 · 색인 #15 → #1"
---

# 판단 유보 · 판단 유보 · 색인 #15 → #1

비교 대상으로 고른 이유 · 직접 인용

제시된 대목은 기존 Transformer의 주장을 다시 설명합니다. 병렬 모듈을 변경한 후속 실험만으로 원 모델의 비순환 구조가 준 효과까지 독립적으로 입증할 수 없습니다.

## 논증을 제시한 글 · [[reading-10]]
Parallel Attention Mechanisms in Neural Machine Translation

순환과 합성곱을 전면 배제한 attention 기반 Transformer가 더 병렬화 가능하고 학습 시간이 크게 짧으며, 번역 품질이 우수하다는 주장이다.

1쪽 · https://arxiv.org/pdf/1810.12427#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 recurrence와 convolution 없이 attention만으로 구성되며, 두 기계번역 과제에서 더 병렬화 가능하고 학습 시간이 훨씬 적게 들면서 성능도 더 좋다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
좌우 모두 같은 핵심 명제, 즉 순환/합성곱 없이 attention만으로 번역 성능과 학습 병렬성을 확보한다는 결론을 제시한다. 오른쪽은 이를 모델 설계와 실험 결과로 직접 주장하고, 왼쪽은 그 동일한 Transformer를 수정한 뒤에도 같은 방향의 효과를 보고하므로, 좁게는 ‘attention-only Transformer가 병렬성과 학습 효율을 높이고 번역 품질을 개선한다’는 점에서 지지 관계다. 다만 왼쪽은 후속 변형 결과이므로 원 논문의 전제 전체를 그대로 재현한다고 보긴 어렵다.

왼쪽은 Transformer를 병렬 attention으로 바꿔 sequential operations를 줄이고 training time을 낮추며 BLEU를 개선했다고 직접 말하고, 오른쪽은 Transformer가 recurrence와 convolution 없이 attention만으로 구성되며 두 번역 과제에서 더 병렬화 가능하고 학습 시간이 적고 성능이 좋다고 명시해 핵심 명제가 일치한다.

## 독립 검토
제시된 대목은 기존 Transformer의 주장을 다시 설명합니다. 병렬 모듈을 변경한 후속 실험만으로 원 모델의 비순환 구조가 준 효과까지 독립적으로 입증할 수 없습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
