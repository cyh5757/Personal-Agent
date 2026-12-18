---
name: relation-44
description: "지지 · 판단 유보 · 색인 #28 → #1"
---

# 지지 · 판단 유보 · 색인 #28 → #1

비교 대상으로 고른 이유 · 공통 개념 · 자기어텐션, 트랜스포머

두 문헌은 같은 핵심 주장에 근거를 둔다. target은 self-attention의 O(1) sequential operations와 O(1) path length, 그리고 번역 성능·학습 시간 개선을 제시하고, left는 이를 근거로 순환 구조 없이도 Transformer가 고품질 번역과 학습 병렬성을 얻는다고 요약한다. 다만 left는 '깊은 Transformer' 맥락에서 결과를 말하므로, 동일한 general claim을 직접 반복하는 수준으로만 support로 볼 수 있다.

## 논증을 제시한 글 · [[reading-19]]
Learning Deep Transformer Models for Machine Translation

트랜스포머는 순환과 합성곱을 배제한 채 attention만으로 구성되며, self-attention은 층당 sequential operation이 O(1)이고 최대 경로 길이도 O(1)이라 병렬화에 유리하다. 또한 번역 실험에서 더 나은 품질과 더 짧은 학습 시간이 보고되었다.

1810쪽 · https://aclanthology.org/P19-1176.pdf#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 recurrence와 convolution 없이 attention만으로 설계되었고, self-attention의 낮은 sequential complexity와 짧은 path length 덕분에 더 병렬화 가능하며, 기계번역에서 품질과 학습 효율이 향상되었다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 지지
전자는 인코더 계산이 beam size에 독립적이고 한 번만 실행된다는 구체적 근거로 병렬성과 속도 이점을 설명하고, 후자는 recurrence/convolution 제거와 더 높은 병렬성·짧은 학습 시간을 동일한 핵심 주장으로 제시하므로 같은 정확한 주장에 대한 독립적 근거를 제공한다.

두 절은 같은 분야의 논의를 담지만, 좌측은 깊은 인코더의 추론 속도와 빔 크기 독립성(인코딩은 한 번만 수행됨)을 말하고, 우측은 Transformer가 순환·합성곱을 배제하고 attention만으로 구성되며 병렬화와 학습 시간에서 유리하다고 소개합니다. 좌측은 우측의 ‘순환/합성곱 배제’에 대한 독립적 근거가 아니며, 속도 개선의 구체 원인도 인코딩이 한 번만 수행된다는 구현적 설명에 국한됩니다.

## 독립 검토
left는 깊은 Transformer의 성능·학습속도 개선을 말할 뿐, target의 self-attention 복잡도나 병렬성 근거를 직접 뒷받침하지 않습니다. 반면 target은 recurrence와 convolution을 배제한 attention-only 설계와 더 높은 병렬화 가능성, 더 짧은 학습 시간을 명시합니다.

## 남은 반론
left의 결론은 다른 조건의 deep Transformer 비교에 국한되어 있어, target의 일반적 구조 주장과 번역 성능·병렬성 향상을 동일한 범위로 일반화할 수 없습니다.

[[argument]] · [[escalations]]
