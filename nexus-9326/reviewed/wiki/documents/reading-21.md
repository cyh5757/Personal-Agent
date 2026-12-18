---
name: reading-21
description: "Very Deep Transformers for Neural Machine Translation"
---

# Very Deep Transformers for Neural Machine Translation

Xiaodong Liu, Kevin Duh, Liyuan Liu, Jianfeng Gao (2020) · https://arxiv.org/abs/2008.07772

arXiv v2 · [[category-3]] 번역 및 생성 · [[concept-3]] 트랜스포머 · [[concept-6]] 인코더-디코더 · [[concept-12]] 아키텍처 깊이 · [[concept-10]] 스케일링

## 방법
표준 Transformer 번역 모델에 ADMIN 초기화를 적용해 매우 깊은 인코더-디코더 구조를 학습하고, WMT14 EN-FR/EN-DE에서 6층 기준 모델과 BLEU·TER·METEOR로 비교했다.

## 논지
초기화만 안정화하면 표준 Transformer도 훨씬 깊게 학습할 수 있으며, 60-12층 모델이 6-6층보다 최대 2.5 BLEU 높고 두 번역 벤치마크에서 새 최고 성능을 낸다.

## 근거 · 1쪽
논문은 매우 깊은 Transformer 번역 모델을 탐구하며, ADMIN 초기화로 60개 인코더층과 12개 디코더층까지 안정적으로 학습 가능하고 6층 기준보다 최대 2.5 BLEU 향상을 보인다고 요약한다.

https://arxiv.org/pdf/2008.07772#page=1

## 근거 · 3쪽
표 1은 60L-12L의 기본 초기화가 발산하지만 ADMIN은 FR/DE에서 각각 43.8/30.1 BLEU를 내고 기준 6L-6L보다 2.5 BLEU 높게 보고한다.

https://arxiv.org/pdf/2008.07772#page=3

## 서지와 논증 관계
[[work-w3066373881]]

- [[relation-41]] · 검토 동의 · 보완 → [[work-w2963542740]]
- [[relation-43]] · 판단 유보 · 조건 한정 → [[work-w2964093309]]
- [[relation-54]] · 판단 유보 · 판단 유보 ← [[work-w3040573126]]
- [[relation-59]] · 판단 유보 · 판단 유보 ← [[work-w3102816807]]
- [[relation-62]] · 판단 유보 · 지지 → [[work-w1816313093]]
- [[relation-68]] · 판단 유보 · 판단 유보 ← [[work-w3177828909]]

## 한계
깊은 기본 초기화는 발산해 학습이 불가능했고, 실험은 16GB GPU에 맞는 단일 GPU 규모로 제한되었으며, 더 깊은 인코더가 더 깊은 디코더보다 유리한지에 대한 완전한 일반화는 제시하지 않는다.

[[argument]]
