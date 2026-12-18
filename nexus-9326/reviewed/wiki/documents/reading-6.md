---
name: reading-6
description: "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows"
---

# Swin Transformer: Hierarchical Vision Transformer using Shifted Windows

Ze Liu, Yutong Lin, Yue Cao, Han Hu, Yixuan Wei, Zheng Zhang, Stephen Ching-Feng Lin, Baining Guo (2021) · https://arxiv.org/abs/2103.14030

arXiv v2 · [[category-1]] 모델 구조 · [[concept-3]] 트랜스포머 · [[concept-7]] 자기어텐션 · [[concept-8]] 멀티헤드 · [[concept-9]] 위치 인코딩

## 방법
입력을 작은 패치로 나눈 뒤 계층적으로 패치 병합을 수행하고, 각 블록에서는 비중첩 윈도우 자기어텐션과 다음 층의 shifted window를 번갈아 써서 지역적 상호작용과 윈도우 간 연결을 동시에 만들었다. 상대적 위치 편향도 self-attention에 넣어 학습한다.

## 논지
이 계층적 윈도우 트랜스포머는 이미지 크기에 대해 선형 복잡도를 가지면서도 다양한 해상도의 특징맵을 만들어 분류, 탐지, 분할에 공통 백본으로 쓸 수 있으며, 실제로 COCO와 ADE20K에서 기존 최고 성능을 넘었다.

## 근거 · 1쪽
저자는 패치 기반 계층 구조와 shifted window 자기어텐션을 제안하며, 이를 통해 일반 목적 비전 백본을 만들고 이미지 크기에 대해 선형 복잡도를 달성한다고 설명한다.

https://arxiv.org/pdf/2103.14030#page=1

## 근거 · 2쪽
shifted window는 이전 층의 윈도우 사이 연결을 만들어 모델링력을 높이고, 실험에서 슬라이딩 윈도우보다 지연은 더 낮거나 비슷하면서도 분류·탐지·분할 성능은 비슷하게 유지된다고 보고한다.

https://arxiv.org/pdf/2103.14030#page=2

## 서지와 논증 관계
[[work-w3138516171]]

- [[relation-5]] · 판단 유보 · 지지 → [[work-w2626778328]]
- [[relation-21]] · 판단 유보 · 판단 유보 → [[work-w3030520226]]
- [[relation-56]] · 판단 유보 · 판단 유보 → [[work-w2966683369]]
- [[relation-67]] · 판단 유보 · 판단 유보 ← [[work-w4384918448]]

## 한계
표현력 향상을 위해 윈도우를 shift하면 구현 복잡성과 일부 추가 계산이 생기고, 입력 크기나 윈도우 크기가 바뀌면 fine-tuning과 보간이 필요하다. 또한 이 논문은 비전 백본에 초점을 두어 언어 분야의 효과는 직접 검증하지 않았다.

[[argument]]
