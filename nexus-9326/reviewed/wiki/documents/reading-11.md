---
name: reading-11
description: "Weighted Transformer Network for Machine Translation"
---

# Weighted Transformer Network for Machine Translation

Karim Ahmed, Nitish Shirish Keskar, Richard Socher (2017) · https://arxiv.org/abs/1711.02132

arXiv v1 · [[category-6]] 비교·한계 · [[concept-1]] 어텐션 · [[concept-3]] 트랜스포머 · [[concept-7]] 자기어텐션 · [[concept-8]] 멀티헤드

## 방법
Transformer의 멀티헤드 어텐션을 여러 자기어텐션 브랜치로 바꾸고, 브랜치 결합 가중치(α, κ)를 학습하며 마지막 10K 단계는 고정하는 방식으로 기계번역을 학습했다. WMT 2014 영어-독일어와 영어-프랑스어에서 BLEU와 수렴 속도를 비교해 평가했다.

## 논지
저자들은 브랜치형 자기어텐션으로 바꾼 Weighted Transformer가 기존 Transformer보다 더 적은 계산으로 더 잘 학습되며, 번역 성능도 WMT 2014 EN-DE/EN-FR에서 향상된다고 주장한다. 구체적으로 작은/큰 설정에서 BLEU가 각각 0.5~1.1, 0.4~0.8 정도 개선되고, 수렴은 15~40% 빨라진다고 보고한다.

## 근거 · 1쪽
저자들은 Weighted Transformer가 baseline Transformer보다 BLEU가 높고 수렴이 15–40% 빠르다고 요약하며, 자기어텐션 브랜치들을 학습적으로 결합하는 수정안을 제안한다.

https://arxiv.org/pdf/1711.02132#page=1

## 근거 · 8쪽
저자들은 top-k 게이팅으로 바꾼 실험이 제안한 정규화 방식보다 큰 폭으로 나쁘다고 보고하고, 브랜치 수가 보통 16개 미만이라 희소 게이팅이 표현력을 잃는다고 해석한다.

https://arxiv.org/pdf/1711.02132#page=8

## 서지와 논증 관계
[[work-w2767989436]]

- [[relation-10]] · 판단 유보 · 판단 유보 → [[work-w2626778328]]
- [[relation-14]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-22]] · 검토 동의 · 지지 ← [[work-w2898627924]]
- [[relation-51]] · 판단 유보 · 판단 유보 ← [[work-w4385763767]]
- [[relation-55]] · 판단 유보 · 판단 유보 ← [[work-w2966683369]]
- [[relation-57]] · 판단 유보 · 판단 유보 ← [[work-w2963542740]]
- [[relation-71]] · 판단 유보 · 판단 유보 ← [[work-w4384918448]]

## 한계
성능 향상은 브랜치 수가 적은 설정에서 확인되었고, 너무 많은 헤드나 층을 늘리면 성능이 오히려 떨어질 수 있다. 또한 게이팅이나 랜덤/균등 가중치는 학습된 가중치보다 성능이 낮아, 제안 구조가 항상 단순한 희소 게이팅으로 대체되지는 않는다.

[[argument]]
