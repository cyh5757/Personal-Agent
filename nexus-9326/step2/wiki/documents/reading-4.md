---
name: reading-4
description: "Weighted Transformer Network for Machine Translation"
---

# Weighted Transformer Network for Machine Translation

Karim Ahmed, Nitish Shirish Keskar, Richard Socher (2017) · https://arxiv.org/abs/1711.02132

arXiv v1 · [[category-1]] 트랜스포머·자기주의 · [[concept-3]] 성능 향상 · [[concept-5]] 어텐션 가중치 · [[concept-1]] 병렬화 · [[concept-6]] 인코더-디코더

## 방법
기존 Transformer의 multi-head attention을 여러 self-attention branch로 바꾸고, 각 branch의 결합 비율(κ, α)을 학습하며 decoder에서는 마스킹을 유지한 채 WMT 2014 EN-DE/EN-FR 번역에서 성능과 수렴 속도를 비교했다.

## 논지
가중 브랜치형 self-attention은 원래 Transformer보다 더 적은 계산비용으로 더 좋은 번역 성능을 내며, 학습도 더 빨리 수렴한다는 것이 저자의 주장이다. 실험에서 EN-DE와 EN-FR에서 각각 BLEU가 향상되었고, 수렴은 15~40% 빨라졌다고 보고한다.

## 근거 · 1쪽
Weighted Transformer는 baseline network보다 BLEU가 높고 15–40% 더 빨리 수렴한다고 보고하며, EN-DE에서 0.5 BLEU, EN-FR에서 0.4 BLEU의 향상을 제시한다.

https://arxiv.org/pdf/1711.02132#page=1

## 근거 · 8쪽
저자는 top-k gate로 바꾸는 방식이 제안한 정규화/결합 전략보다 크게 나쁘며, branch 수가 적어서 표현력이 줄어든다고 설명한다.

https://arxiv.org/pdf/1711.02132#page=8

## 서지와 논증 관계
[[work-w2767989436]]

- [[relation-3]] · 검토 동의 · 문헌 소개 → [[work-w2626778328]]
- [[relation-4]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-5]] · 판단 유보 · 판단 유보 ← [[work-w2898627924]]

## 한계
분기 수가 보통 16개 미만이라 희소 게이팅은 표현력을 잃어 성능이 떨어졌고, 저자도 더 많은 branch와 sparse gate 조합은 향후 과제로 남겨 두었다. 또한 개선은 특정 데이터셋과 하이퍼파라미터 설정에서 검증된 결과다.

[[argument]]
