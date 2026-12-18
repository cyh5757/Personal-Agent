---
name: relation-45
description: "지지 · 판단 유보 · 색인 #27 → #1"
---

# 지지 · 판단 유보 · 색인 #27 → #1

비교 대상으로 고른 이유 · 공통 개념 · 멀티헤드, 자기어텐션

두 문단 모두 동일한 핵심 명제를 직접 진술한다. 한쪽은 Transformer가 recurrence와 convolutions를 버리고 attention만 사용한다고 밝히고, 다른 쪽도 같은 구조적 주장과 함께 번역 품질 향상, 병렬성, 학습 시간 단축을 실험으로 제시한다. 다만 근거의 범위는 제시된 두 번역 과제에 한정된다.

## 논증을 제시한 글 · [[reading-18]]
Deep Modular Co-Attention Networks for Visual Question Answering

입력·출력 순서 정보를 위해 재귀와 convolution 없이 attention만으로 동작하는 Transformer를 제안하며, 기계번역에서 더 좋은 품질을 내면서 더 병렬화 가능하고 학습 시간이 짧다고 보고한다.

1쪽 · https://arxiv.org/pdf/1906.10770#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

모델은 recurrent나 convolution을 완전히 배제하고 attention만으로 구성되며, 두 번역 과제에서 품질이 더 좋고 병렬화가 잘되며 학습 시간이 크게 줄었다고 보고한다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
전자는 어텐션 전용 구조의 번역 성능·병렬성·학습시간 이점을 제시하고, 후자는 같은 핵심 주장(순환 구조 제거와 번역 성능/병렬성 향상)을 독립적으로 같은 방향에서 보고하므로 supports가 가장 구체적이다.

제시된 대상은 순환·합성곱을 배제한 어텐션 전용 번역 모델이 병렬성과 성능을 높였다는 주장이다. 그러나 좌측 출처는 VQA용 MCAN으로, 질문·이미지에 대한 self-attention/guided-attention을 다루며 번역, 순환 제거, 병렬화, 학습시간에 대한 독립적 근거를 제공하지 않는다. 따라서 두 발췌문은 같은 정확한 주장에 대한 지원 관계로 정렬되지 않는다.

## 독립 검토
원문은 Transformer가 recurrence와 convolution을 버리고 두 번역 과제에서 성능·병렬성·학습시간 이점을 보인다고 직접 말해, 제안의 핵심 명제는 지지된다. 그러나 제시된 두 문단 모두 후속 연구의 조건과 한계를 다루지 않으므로, ‘후속 연구에서 어떤 조건과 한계가 드러났는가’라는 확장된 결론은 이 인용만으로는 확인할 수 없다.

## 남은 반론
범위를 원 논문의 두 번역 실험으로 한정하면 supports가 가능하지만, 후속 연구의 조건·한계를 포함하는 인과적 일반화는 별도 근거가 필요하다.

[[argument]] · [[escalations]]
