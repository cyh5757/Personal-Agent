---
name: reading-8
description: "A Survey on Vision Transformer"
---

# A Survey on Vision Transformer

Kai Han, Yunhe Wang, Hanting Chen, Xinghao Chen, Jianyuan Guo, Zhenhua Liu, Yehui Tang, An Xiao, Chunjing Xu, Yixing Xu (2022) · https://arxiv.org/abs/2012.12556

arXiv v6 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-7]] 반박 · [[concept-2]] 설명성 · [[concept-3]] 충실성

## 방법
비전 트랜스포머와 자가주의의 구조, 적용 분야, 변형들을 정리하는 서베이로서, 표준 Transformer의 self-attention 계산식과 positional encoding, multi-head attention, FFN, residual connection을 설명하고(ViT, DETR, Deformable DETR 등 대표 모델 표와 본문), 이를 바탕으로 컴퓨터 비전에서의 사용 맥락을 분류해 비교한다.

## 논지
이 논문은 Transformer가 시각 과제에서 CNN·RNN과 비슷하거나 더 나은 성능을 보이며, 특히 긴 거리 의존성과 병렬 계산 이점 때문에 비전 분야의 유력한 대안이 되고 있다고 정리한다. 또한 비전용 Transformer를 backbone, 고/중수준 비전, 저수준 비전, 비디오 처리로 나누어 장단점과 향후 과제를 제시한다.

## 근거 · 1쪽
서베이의 초록에서 Transformer가 NLP에서 출발한 뒤 비전 과제에서도 강한 표현력과 높은 성능을 보여 CNN·RNN에 비슷하거나 더 나은 결과를 내고 있다고 요약한다.

https://arxiv.org/pdf/2012.12556#page=1

## 근거 · 4쪽
본문에서 시각 과제용 Transformer의 장점으로 CNN 대비 장거리 특성 포착과 RNN 대비 병렬 계산 가능성을 제시하며, 이를 기반으로 비전에서의 활용 가치를 설명한다.

https://arxiv.org/pdf/2012.12556#page=4

## 근거 · 16쪽
비전 트랜스포머의 해석가능성은 여전히 어렵고, 현재 문헌은 직관적으로만 효과를 분석한다고 정리한다. 또한 위치 임베딩이 중요하며, 과대매개변수화가 해석가능성의 한 단서일 수 있다고 언급한다.

https://arxiv.org/pdf/2012.12556#page=16

## 근거 · 16쪽
효율적 트랜스포머도 열린 문제라고 하며, 기존 압축 방법은 복잡하고 NLP용으로 고안돼 CV에 그대로 맞지 않을 수 있다고 지적한다.

https://arxiv.org/pdf/2012.12556#page=16

## 서지와 논증 관계
[[work-w3187418919]]

- [[relation-7]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-23]] · 판단 유보 · 지지 → [[work-w1514535095]]
- [[relation-34]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]
- [[relation-41]] · 판단 유보 · 지지 → [[work-w2133564696]]
- [[relation-153]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-207]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-212]] · 판단 유보 · 문헌 소개 → [[work-w4285175926]]
- [[relation-219]] · 판단 유보 · 판단 유보 → [[work-w3006881356]]

## 한계
설명가능성 자체를 검증하는 실험은 없고, 주로 기존 연구를 요약하는 서베이이므로 attention 가중치가 실제로 설명이 되는지에 대한 직접 판정은 제시하지 않는다. 또한 대규모 데이터와 상관관계만으로 성능 향상을 설명하는 경향을 지적하면서도, 왜 잘 작동하는지의 명확한 해석은 여전히 어렵다고 적는다(166-167).

[[argument]]
