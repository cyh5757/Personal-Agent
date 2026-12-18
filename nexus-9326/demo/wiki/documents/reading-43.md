---
name: reading-43
description: "BERTology Meets Biology: Interpreting Attention in Protein Language Models"
---

# BERTology Meets Biology: Interpreting Attention in Protein Language Models

Jesse Vig, Ali Madani, Lav R. Varshney, Caiming Xiong, Richard Socher, Nazneen Fatema Rajani (2020) · https://arxiv.org/abs/2006.15222

arXiv v3 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-10]] 해석가능성 · [[concept-12]] 어텐션 시각화 · [[concept-14]] 내부표상

## 방법
단백질용 Transformer 5개(TapeBert, ProtBert, ProtBert-BFD, ProtAlbert, ProtXLNet)의 attention을 사후 분석하고, contact map·binding site·PTM·secondary structure·아미노산·substitution matrix와의 정합도를 계산했다. 고신뢰 attention 비율(pα)과 임계값 기반 비율을 쓰고, 층별 probing classifier와 무작위 attention 재배열 null model, Bonferroni 보정을 함께 사용했다. 3차원 구조 시각화도 제시했다.

## 논지
이 논문의 핵심 결론은, 단백질 언어모델의 attention이 무작위 상관 신호만은 아니며 구조·기능 정보를 상당 부분 담는다는 것이다. 깊은 층일수록 contact와 binding site를 더 많이 겨냥했고, attention은 아미노산 치환 관계와도 상당히 일치했다. 다만 저자들은 이 분석이 associative할 뿐 causal explanation은 아니라고 분명히 제한한다.

## 근거 · 1쪽
저자들은 단백질 Transformer를 attention 관점에서 해석하는 방법을 제안하고, hidden state와 attention을 비교하며 3차원 구조 맥락의 시각화를 제시한다고 밝힌다.

https://arxiv.org/pdf/2006.15222#page=1

## 근거 · 4쪽
저자들은 이 모든 분석이 순수한 연관성 분석이며 attention과 모델 행동의 인과적 연결을 세우려는 것이 아니라고 명시한다.

https://arxiv.org/pdf/2006.15222#page=4

## 서지와 논증 관계
[[work-w3037620288]]

- [[relation-105]] · 검토 동의 · 문헌 소개 → [[work-w3030406438]]
- [[relation-115]] · 판단 유보 · 문헌 소개 → [[work-w2977162702]]
- [[relation-134]] · 판단 유보 · 판단 유보 ← [[work-w3011574394]]
- [[relation-137]] · 판단 유보 · 문헌 소개 ← [[work-w7197046484]]
- [[relation-177]] · 판단 유보 · 판단 유보 → [[work-w2118463056]]
- [[relation-178]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]
- [[relation-190]] · 판단 유보 · 판단 유보 → [[work-w1514535095]]
- [[relation-201]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-217]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]

## 한계
저자 스스로 밝히듯 이 분석은 attention과 모델 행동의 인과를 증명하지 않으며, 예측의 설명을 직접 제시하지도 않는다. 또한 contact·binding site·PTM 정합도는 높은 상관을 보여도, 세부적 상호작용은 고전적 정의와 다를 수 있고, layerwise probing만으로는 attention이 어떻게 지식을 활용하는지까지 설명하지 못한다.

[[argument]]
