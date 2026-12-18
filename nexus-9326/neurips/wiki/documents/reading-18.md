---
name: reading-18
description: "Deep Modular Co-Attention Networks for Visual Question Answering"
---

# Deep Modular Co-Attention Networks for Visual Question Answering

Yu Zhou, Jun Yu, Yuhao Cui, Dacheng Tao, Qi Chuan Tian (2019) · https://arxiv.org/abs/1906.10770

arXiv v1 · [[category-1]] 모델 구조 · [[concept-1]] 어텐션 · [[concept-7]] 자기어텐션 · [[concept-8]] 멀티헤드 · [[concept-6]] 인코더-디코더

## 방법
VQA에서 질문·이미지를 함께 다루기 위해, 자기어텐션과 guided-attention을 기본 단위로 묶은 Modular Co-Attention(MCA) 층을 만들고 이를 여러 층으로 쌓는 두 방식(스태킹, 인코더-디코더)으로 MCAN을 학습했다. 입력은 Faster R-CNN 기반 객체 특징과 GloVe+LSTM 질문 특징이며, 마지막에는 attention reduction과 선형 멀티모달 융합 뒤 BCE 분류기로 답을 예측한다.

## 논지
깊게 쌓은 MCA가 질문 내부·이미지 내부·질문-이미지 간 상호작용을 동시에 더 잘 모델링해, 얕은 co-attention보다 VQA 성능을 더 크게 높인다는 것이 핵심 주장이다. 특히 자기어텐션과 guided-attention을 결합한 MCAN이 VQA-v2에서 기존 최고 성능을 넘어섰다고 보고한다.

## 근거 · 1쪽
이 연구는 shallow co-attention보다 깊은 MCA를 제안하며, SA와 GA를 모듈식으로 결합해 깊게 쌓는 것이 VQA 성능을 높인다고 주장한다.

https://arxiv.org/pdf/1906.10770#page=1

## 근거 · 6쪽
층 수를 늘리면 성능이 향상되다가 L=6에서 포화되며, 그 원인을 학습 불안정으로 설명한다. 또한 스태킹은 초기 질문 SA의 오차가 이미지 GA를 해칠 수 있어 인코더-디코더가 더 낫다고 본다.

https://arxiv.org/pdf/1906.10770#page=6

## 서지와 논증 관계
[[work-w2966683369]]

- [[relation-33]] · 판단 유보 · 보완 → [[work-w2133564696]]
- [[relation-45]] · 판단 유보 · 지지 → [[work-w2626778328]]
- [[relation-55]] · 판단 유보 · 판단 유보 → [[work-w2767989436]]
- [[relation-56]] · 판단 유보 · 판단 유보 ← [[work-w3138516171]]

## 한계
깊은 co-attention은 층을 늘리면 성능이 어느 정도까지는 좋아지지만, L이 커질수록 학습이 불안정해져 6층 부근에서 포화된다. 또한 스태킹은 초반 층의 부정확한 질문 자기어텐션을 이후 단계에 그대로 넘겨 이미지 guided-attention을 해칠 수 있어, 인코더-디코더가 더 유리하다고 지적한다.

[[argument]]
