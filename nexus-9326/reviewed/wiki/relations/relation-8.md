---
name: relation-8
description: "판단 유보 · 판단 유보 · 색인 #13 → #1"
---

# 판단 유보 · 판단 유보 · 색인 #13 → #1

비교 대상으로 고른 이유 · 직접 인용

소스는 TARGET 논문을 직접 언급하며, Llama 2 저자들이 Llama 1에서의 설정을 따랐다고만 설명한다. TARGET인 Attention Is All You Need의 입장, 비판, 또는 독자적 결과는 제시되지 않는다.

## 논증을 제시한 글 · [[reading-9]]
Llama 2: Open Foundation and Fine-Tuned Chat Models

소스는 TARGET 논문을 직접 언급하며, Llama 2 저자들이 Llama 1에서의 설정을 따랐다고만 설명한다. TARGET인 Attention Is All You Need의 입장, 비판, 또는 독자적 결과는 제시되지 않는다.

5쪽 · https://arxiv.org/pdf/2307.09288#page=5

## 비교 대상 · [[reading-1]]
Attention Is All You Need

순환·합성곱을 배제하고 어텐션만으로 만든 트랜스포머를 제안하며, 번역에서 더 나은 성능과 효율을 보였다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
두 문단 모두 같은 핵심 주장, 즉 순환/합성곱 없이 attention만으로 번역 성능과 병렬성을 확보한다는 점을 직접 진술한다. 다만 왼쪽은 실험 결과와 복잡도 표로 근거를 제시하고, 오른쪽은 이를 요약해 제안과 성능 우위를 말하므로 관계는 support가 적절하다. 오른쪽의 'requiring significantly less time to train'은 왼쪽의 'more parallelizable and requiring significantly less time to train'과 대응한다.

왼쪽은 Transformer가 recurrence와 convolution 없이 attention만으로 구성되고 두 번역 과제에서 더 나은 품질, 더 높은 병렬성, 더 짧은 학습 시간을 보였다고 직접 말한다. 오른쪽도 같은 핵심 결론을 요약해 재진술하므로 support로 맞다.

## 독립 검토
TARGET 0의 핵심은 순환·합성곱 없이 어텐션만으로 구성한 새로운 시퀀스 변환 아키텍처를 제안하고, 번역 과제에서 기존보다 더 나은 성능과 더 큰 병렬성/학습 효율을 보였다는 주장이다. SOURCE는 Llama 2의 학습 설정 설명으로, 트랜스포머를 채택했다고만 말하며 이 성능 비교나 아키텍처 제안의 정당화는 다루지 않는다.

## 남은 반론
강한 반독해는 SOURCE가 단지 트랜스포머 계열 설계를 따랐다는 사실만 언급할 뿐, TARGET의 ‘순수 어텐션 아키텍처가 번역에서 우수하다’는 결론을 지지하거나 반박하지 않는다는 점이다. 따라서 같은 계열 언급만으로는 대응 관계가 성립하지 않는다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

소스는 TARGET 논문을 직접 언급하며, Llama 2 저자들이 Llama 1에서의 설정을 따랐다고만 설명한다. TARGET인 Attention Is All You Need의 입장, 비판, 또는 독자적 결과는 제시되지 않는다.

강한 반독해는 SOURCE가 단지 트랜스포머 계열 설계를 따랐다는 사실만 언급할 뿐, TARGET의 ‘순수 어텐션 아키텍처가 번역에서 우수하다’는 결론을 지지하거나 반박하지 않는다는 점이다. 따라서 같은 계열 언급만으로는 대응 관계가 성립하지 않는다.
