---
name: relation-199
description: "판단 유보 · 판단 유보 · 색인 #39 → #17"
---

# 판단 유보 · 판단 유보 · 색인 #39 → #17

비교 대상으로 고른 이유 · 공통 개념 · 설명성, 충실성, 해석가능성

해당 발췌문에서는 벡터 크기나 특수 토큰에 대한 같은 검사를 확인할 수 없습니다.

## 논증을 제시한 글 · [[reading-37]]
Explaining Explanations: Interpretability Methods for Discourse Analysis of Transformer Attention Maps

Transformer의 attention 가중치만 보지 말고 실제로 더해지는 벡터까지 함께 해석해야 하며, 이렇게 보면 특수토큰의 큰 가중치가 곧 큰 혼합을 뜻하지는 않는다.

107쪽 · https://aclanthology.org/2026.lrec-1.8.pdf#page=1

## 비교 대상 · [[reading-15]]
Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

attention weight만 보면 실제 혼합 정도를 과대평가할 수 있으며, 실제로 더해지는 벡터의 크기를 보면 ［CLS］, ［SEP］ 같은 토큰은 큰 가중치에도 실제 혼합 기여가 크지 않다는 점이 드러난다.

294쪽 · https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf#page=3

## 최초 제안과 이견 · 지지
양쪽 모두 attention weight만으로는 Transformer 내부의 실제 정보 혼합을 정확히 알기 어렵고, 더 실제적인 양을 함께 봐야 한다는 좁은 명제를 지지한다. 왼쪽은 담화분석과 LRP 맥락에서 attention map을 단순 가중치가 아니라 실제 해석 가능한 설명으로 읽기 위해, 특수토큰에 높은 relevance가 있어도 그것이 곧 실질적 의미 기여를 뜻하지 않을 수 있음을 보인다. 오른쪽은 벡터 노름을 직접 측정해 ［CLS］, ［SEP］에 높은 weight가 배정되어도 실제로 더해지는 벡터는 크지 않아 혼합이 과대평가될 수 있음을 보인다.

양쪽 모두 attention weight만으로는 실제 혼합량을 정확히 반영하지 못하고, 실제로 더해지는 벡터까지 봐야 한다는 같은 좁은 결론을 각각 직접 제시한다. 왼쪽은 LRP 기반 attention map 해석에서 특수 토큰의 높은 relevance를 해석상의 함정으로 다루며, 오른쪽은 벡터 노름을 직접 재서 특수 토큰의 큰 weight에도 실제 추가 벡터가 작음을 보인다.

## 독립 검토
해당 발췌문에서는 벡터 크기나 특수 토큰에 대한 같은 검사를 확인할 수 없습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
