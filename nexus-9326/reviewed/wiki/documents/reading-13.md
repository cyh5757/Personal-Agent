---
name: reading-13
description: "Sequence to Sequence Learning with Neural Networks"
---

# Sequence to Sequence Learning with Neural Networks

Ilya Sutskever, Oriol Vinyals, Quoc Viet Le (2014) · https://arxiv.org/abs/1409.3215

arXiv v3 · [[category-3]] 번역 및 생성 · [[concept-2]] 순환 신경망 · [[concept-6]] 인코더-디코더 · [[concept-4]] 장기 의존성 · [[concept-11]] 희귀어 처리

## 방법
입력 문장을 한 LSTM 인코더로 고정 길이 벡터로 압축한 뒤, 다른 깊은 LSTM 디코더가 그 벡터를 조건으로 목표 문장을 생성하는 인코더-디코더 번역 방식이다. 저자들은 입력 문장을 역순으로 뒤집어 짧은 시점 의존성을 늘리고 최적화를 쉽게 했으며, 빔 서치로 직접 번역하거나 SMT의 n-best 후보를 재채점했다 (block 2, 24).

## 논지
이 논문은 최소한의 구조 가정만으로도 LSTM 기반 시퀀스-투-시퀀스 모델이 대규모 기계번역에서 phrase-based SMT를 직접 앞설 수 있다고 주장한다. WMT’14 영어-프랑스어에서 직접 번역 BLEU 34.81을 얻었고, SMT 1000-best 재채점으로 36.5까지 올렸으며, 긴 문장에서도 성능 저하가 크지 않았다고 보고한다 (block 10, 35).

## 근거 · 1쪽
직접 번역에서 WMT’14 영어-프랑스어 test BLEU 34.81을 얻었고, 1000-best 재채점으로 36.5까지 향상되었다.

https://arxiv.org/pdf/1409.3215#page=1

## 근거 · 6쪽
고정 어휘 때문에 OOV는 UNK로 처리되며, 직접 번역은 최고 WMT’14 결과 37.0보다 낮다.

https://arxiv.org/pdf/1409.3215#page=6

## 서지와 논증 관계
[[work-w2130942839]]

- [[relation-16]] · 판단 유보 · 지지 ← [[work-w1816313093]]
- [[relation-23]] · 판단 유보 · 판단 유보 → [[work-w1815076433]]
- [[relation-26]] · 판단 유보 · 문헌 소개 ← [[work-w2133564696]]
- [[relation-27]] · 판단 유보 · 문헌 소개 ← [[work-w3171649327]]
- [[relation-28]] · 판단 유보 · 보완 ← [[work-w3040573126]]
- [[relation-29]] · 판단 유보 · 판단 유보 ← [[work-w2963542740]]
- [[relation-30]] · 판단 유보 · 지지 ← [[work-w3102816807]]
- [[relation-31]] · 판단 유보 · 판단 유보 ← [[work-w2964093309]]
- [[relation-48]] · 판단 유보 · 판단 유보 → [[work-w1810943226]]
- [[relation-49]] · 판단 유보 · 판단 유보 ← [[work-w1869752048]]

## 한계
한계는 어휘를 고정 크기로 제한해 OOV 단어를 UNK로 대체해야 했고, 직접 번역 성능은 여전히 최고 WMT’14 시스템보다 낮았다는 점이다. 저자도 이 방법이 대규모 번역에서는 SMT보다 우수하지만, OOV를 제대로 처리하지 못한다고 명시한다 (block 2, 35).

[[argument]]
