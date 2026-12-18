---
name: reading-11
description: "Quantifying Attention Flow in Transformers"
---

# Quantifying Attention Flow in Transformers

Samira Abnar, Willem H. Zuidema (2020) · https://aclanthology.org/2020.acl-main.385/

ACL Anthology · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성 · [[concept-12]] 어텐션 시각화

## 방법
Transformer의 self-attention을 층별 정보흐름 그래프로 보고, residual connection을 반영한 뒤 attention rollout은 행렬곱으로 누적 전파를 계산하고 attention flow는 최대유량으로 입력 토큰까지의 흐름을 추정함.

## 논지
원시 attention보다 rollout과 flow가 입력 토큰 중요도와 더 잘 맞는 token attention을 제공하며, 특히 숨은표상에서 입력 토큰 식별이 어려워지는 고층에서 더 유용한 진단 도구가 된다.

## 근거 · 4190쪽
두 방법(attention rollout, attention flow)을 post hoc으로 제안하고, 원시 attention보다 입력 토큰 중요도와의 상관이 더 높다고 요약한다.

https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 근거 · 4194쪽
저자들은 본 분석이 causal masking 없는 Transformer encoder에 한정되며, decoder에는 초기 토큰 편향을 보정하는 정규화가 필요하고 단순화 가정 때문에 해석에 주의해야 한다고 적는다.

https://aclanthology.org/2020.acl-main.385.pdf#page=5

## 서지와 논증 관계
[[work-w3022265721]]

- [[relation-10]] · 판단 유보 · 반박 → [[work-w2968210605]]
- [[relation-24]] · 검토 동의 · 보완 → [[work-w1514535095]]
- [[relation-39]] · 판단 유보 · 판단 유보 → [[work-w2118463056]]
- [[relation-42]] · 판단 유보 · 지지 → [[work-w2133564696]]
- [[relation-57]] · 검토 동의 · 보완 → [[work-w2934842096]]
- [[relation-58]] · 판단 유보 · 판단 유보 ← [[work-w4285175926]]
- [[relation-142]] · 판단 유보 · 판단 유보 → [[work-w1902237438]]
- [[relation-181]] · 판단 유보 · 판단 유보 → [[work-w3092292656]]
- [[relation-198]] · 판단 유보 · 판단 유보 ← [[work-w3138698537]]
- [[relation-206]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]

## 한계
Transformer encoder에만 대해 분석했고 causal masking이 없는 설정에 한정된다. 또한 여러 단순화 가정을 쓰므로 attention weight를 정보흐름의 정확한 값으로 해석하면 안 되며, decoder에 바로 적용하려면 receptive field 정규화가 필요하다고 밝힌다.

[[argument]]
