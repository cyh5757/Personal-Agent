---
name: relation-7
description: "지지 · 판단 유보 · 색인 #11 → #1"
---

# 지지 · 판단 유보 · 색인 #11 → #1

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 DETR가 object queries와 transformer encoder-decoder로 최종 예측을 병렬 출력한다고 말해, 순환 구조 없이 병렬 처리를 가능하게 하는 attention 기반 설계를 제시한다. 오른쪽은 Transformer가 recurrence와 convolution을 제거하고 attention만 사용하며, 번역 실험에서 더 병렬화 가능하고 학습 시간이 더 짧다고 주장한다. 과제는 다르지만, 둘 다 순환/순차 구조를 제거한 attention 기반 아키텍처가 병렬성 향상과 효율에 기여한다는 같은 좁은 명제를 지지한다. 다만 왼쪽은 객체 탐지, 오른쪽은 기계번역이므로 성능 근거의 직접 비교는 아니다.

## 논증을 제시한 글 · [[reading-8]]
End-to-End Object Detection with Transformers

DETR는 객체 쿼리와 transformer encoder-decoder만으로 순환 구조 없이 예측을 병렬로 출력하며, attention 기반 구조를 통해 학습 병렬성과 효율을 얻는다.

1쪽 · https://arxiv.org/pdf/2005.12872#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 recurrence와 convolution을 모두 없애고 attention만으로 구성되며, 번역에서 더 병렬화 가능하고 학습 시간이 짧다.

제공 PDF 6쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 보완
두 문서는 같은 질문(왜 트랜스포머가 순차 구조 없이 병렬화와 성능을 확보하는가)에 대해 서로 다른 측면을 보완한다: 하나는 번역 성능과 학습 병렬성의 실험적 결과를, 다른 하나는 어텐션의 계산 복잡도와 위치 인코딩 필요성을 통해 구조적 근거를 제시하므로 직접적인 동일 주장이라기보다 상호 보완 관계다.

제시된 두 인용은 직접적인 보완 관계로 묶기 어렵습니다. TARGET는 순환·합성곱을 배제한 Transformer가 두 번역 과제에서 더 높은 품질, 더 큰 병렬성, 더 짧은 학습 시간을 보였다고 말하지만, SOURCE는 DETR의 객체 탐지 설정과 Transformer encoder-decoder, set prediction을 설명할 뿐 번역 성능이나 학습 병렬성에 대한 근거를 제공하지 않습니다. 따라서 동일 질문에 대한 상보적 증거라고 보기에는 주제와 주장 범위가 맞지 않습니다.

## 독립 검토
왼쪽은 객체 탐지에서 병렬 예측을 설명할 뿐, 번역 성능이나 학습 시간에 대한 근거를 주지 않고, 오른쪽은 recurrence·convolution 제거와 번역 실험 결과를 직접 말한다. 두 문장은 같은 세부 명제라기보다 서로 다른 과제의 일반적 유사성에 머문다.

## 남은 반론
객체 탐지의 병렬 출력과 번역의 병렬화 가능성을 같은 결론으로 묶는 데 필요한 직접적 연결고리가 없고, 후속 연구의 조건·한계도 이 두 발췌만으로는 제시되지 않는다.

[[argument]] · [[escalations]]
