---
name: reading-15
description: "Attention is Not Only a Weight: Analyzing Transformers with Vector Norms"
---

# Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

Goro Kobayashi (2021) · https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf

J-STAGE · 일본어 해설 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성 · [[concept-2]] 설명성

## 방법
Transformer의 attention에서 실제로 더해지는 벡터의 크기(벡터 노름)를 측정해, 기존의 attention weight 관찰과 비교하는 분석을 제안했다. BERT와 기계번역 모델에서 두 방법의 차이를 실험했다.

## 논지
attention weight만 보면 실제 혼합 정도를 과대평가할 수 있으며, 입력 벡터와 변환을 함께 고려한 벡터 노름 기반 분석이 더 정밀하게 Transformer 내부의 혼합을 보여준다는 것이 저자의 주장이다.

## 근거 · 294쪽
attention weight만 관찰하면 실제 혼합 정도와 크게 어긋날 수 있어, 입력 벡터와 변환을 고려한 벡터 노름 기반 분석을 제안했다.

https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf#page=3

## 근거 · 295쪽
BERT에서는 ［CLS］, ［SEP］ 등에 큰 attention weight가 보이지만, 그쪽에서 실제로 더해지는 벡터는 특별히 크지 않아 강하게 섞는다고 보기는 어렵다는 결과를 보였다.

https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf#page=4

## 서지와 논증 관계
[[work-w3138698537]]

- [[relation-14]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-147]] · 판단 유보 · 판단 유보 → [[work-w2253795368]]
- [[relation-198]] · 판단 유보 · 판단 유보 → [[work-w3022265721]]
- [[relation-199]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]
- [[relation-218]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]

## 한계
이 방법은 attention 메커니즘 내부의 혼합만 다루며, 각 층의 feedforward, residual connection, 그리고 입력부터 출력까지의 전체 정보 흐름까지는 아직 포함하지 못한다.

[[argument]]
