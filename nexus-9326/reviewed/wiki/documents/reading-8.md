---
name: reading-8
description: "End-to-End Object Detection with Transformers"
---

# End-to-End Object Detection with Transformers

Nicolas Carion, Francisco Massa, Gabriel Synnaeve, Nicolas Usunier, Alexander Kirillov, Sergey Zagoruyko (2020) · https://arxiv.org/abs/2005.12872

arXiv v3 · [[category-6]] 비교·한계 · [[concept-3]] 트랜스포머 · [[concept-6]] 인코더-디코더 · [[concept-7]] 자기어텐션 · [[concept-5]] 병렬화

## 방법
CNN 백본으로 이미지 특징을 만든 뒤 이를 트랜스포머 인코더-디코더에 넣고, 학습 시에는 Hungarian 알고리즘 기반 이분 매칭 손실로 예측 슬롯과 정답 박스를 1:1로 맞춘다. 디코더는 학습된 object query를 병렬로 디코딩해 각 슬롯에서 class와 box를 직접 출력한다(블록 20-23, 30-34).

## 논지
객체 탐지를 앵커·NMS·proposal 같은 수작업 구성요소 없이 직접 집합 예측으로 바꿀 수 있으며, 트랜스포머의 전역 자기어텐션과 병렬 디코딩을 결합하면 COCO에서 Faster R-CNN과 비슷한 성능을 내고 큰 객체에서는 더 강해진다(블록 1-3, 40-47, 75-76).

## 근거 · 1쪽
직접 집합 예측을 통해 NMS와 anchor 생성 같은 수작업 구성요소를 제거하고, bipartite matching 손실과 transformer encoder-decoder로 최종 탐지를 병렬 출력하는 방법을 제안한다.

https://arxiv.org/pdf/2005.12872#page=1

## 근거 · 9쪽
COCO 검증에서 DETR은 Faster R-CNN과 비슷한 AP를 얻지만 APS는 더 낮고 APL은 크게 좋아지며, 더 긴 학습 스케줄이 필요하다고 보고한다.

https://arxiv.org/pdf/2005.12872#page=9

## 서지와 논증 관계
[[work-w3030520226]]

- [[relation-7]] · 판단 유보 · 지지 → [[work-w2626778328]]
- [[relation-21]] · 판단 유보 · 판단 유보 ← [[work-w3138516171]]
- [[relation-69]] · 판단 유보 · 판단 유보 → [[work-w2963542740]]
- [[relation-70]] · 판단 유보 · 판단 유보 → [[work-w2898627924]]

## 한계
학습에 더 긴 스케줄이 필요하고 작은 객체 성능은 낮다. 저자도 encoder/decoder 깊이, 위치 인코딩, 손실 항목, NMS 여부를 바꿔보며 특히 작은 객체(APS)가 약하다는 점을 반복적으로 보인다(블록 8-9, 41-47, 57-63).

[[argument]]
