---
name: relation-10
description: "판단 유보 · 판단 유보 · 색인 #16 → #1"
---

# 판단 유보 · 판단 유보 · 색인 #16 → #1

비교 대상으로 고른 이유 · 직접 인용

해당 문단은 TARGET 논문이 제안한 attention 층을 기준으로, 이후 저자들이 자신들의 Weighted Transformer에서 이를 어떻게 수정하는지 설명한다. 즉 발화 주체는 인용문 작성자이며, TARGET의 구조(멀티헤드 attention과 FFN 포함)를 언급하지만 직접 반박하거나 그에 대한 독자적 실험 결과를 제시하지는 않는다.

## 논증을 제시한 글 · [[reading-11]]
Weighted Transformer Network for Machine Translation

해당 문단은 TARGET 논문이 제안한 attention 층을 기준으로, 이후 저자들이 자신들의 Weighted Transformer에서 이를 어떻게 수정하는지 설명한다. 즉 발화 주체는 인용문 작성자이며, TARGET의 구조(멀티헤드 attention과 FFN 포함)를 언급하지만 직접 반박하거나 그에 대한 독자적 실험 결과를 제시하지는 않는다.

3쪽 · https://arxiv.org/pdf/1711.02132#page=3

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 순환·합성곱 없이 attention만으로 이루어진 단순한 새 구조이다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
두 초록은 같은 핵심 명제를 거의 동일하게 진술한다. 왼쪽은 기존 Transformer를 요약하며 순환·합성곱을 배제하고 self-attention 중심 구조가 병렬화와 학습 시간 측면의 이점을 주며 번역 성능이 높다고 말한다. 오른쪽도 동일하게 recurrence와 convolutions를 제거한 attention-only Transformer가 더 parallelizable하고 training time이 적으며 두 번역 과제에서 superior quality를 보인다고 보고한다.

두 초록 모두 Transformer가 recurrence와 convolution을 제거하고 self-attention만으로 구성되며, 기계번역에서 더 나은 품질과 더 높은 병렬성, 더 짧은 학습 시간을 보인다고 직접 말해 같은 명제를 지지한다.

## 독립 검토
SOURCE는 자신들의 브랜치드 어텐션 설계 설명이며, TARGET 0의 ‘Transformer는 순환·합성곱 없이 오직 attention만으로 구성된다’는 주장과 같은 명제를 다루지 않습니다. TARGET 1의 복잡도 비교는 self-attention의 경로 길이와 연산량을 정리한 표인데, SOURCE는 그 비교를 반박하거나 그 전제(층 유형 비교, 제한적 self-attention 조건 등)를 겨냥하지 않습니다.

## 남은 반론
가장 강한 반읽기는 SOURCE가 Transformer 계열의 어텐션 층 변형을 제안하므로 같은 주제처럼 보일 수 있다는 점이지만, 이는 별도 아키텍처 제안일 뿐 TARGET의 ‘오직 attention만 사용’ 또는 복잡도 표의 결론을 직접 겨냥하지 않습니다. 따라서 목표 주장에 대한 명시적 이의제기나 독립적 증거로 보기 어렵습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

해당 문단은 TARGET 논문이 제안한 attention 층을 기준으로, 이후 저자들이 자신들의 Weighted Transformer에서 이를 어떻게 수정하는지 설명한다. 즉 발화 주체는 인용문 작성자이며, TARGET의 구조(멀티헤드 attention과 FFN 포함)를 언급하지만 직접 반박하거나 그에 대한 독자적 실험 결과를 제시하지는 않는다.

가장 강한 반읽기는 SOURCE가 Transformer 계열의 어텐션 층 변형을 제안하므로 같은 주제처럼 보일 수 있다는 점이지만, 이는 별도 아키텍처 제안일 뿐 TARGET의 ‘오직 attention만 사용’ 또는 복잡도 표의 결론을 직접 겨냥하지 않습니다. 따라서 목표 주장에 대한 명시적 이의제기나 독립적 증거로 보기 어렵습니다.
