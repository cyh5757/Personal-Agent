---
name: reading-14
description: "Neural Machine Translation by Jointly Learning to Align and Translate"
---

# Neural Machine Translation by Jointly Learning to Align and Translate

Dzmitry Bahdanau, Kyunghyun Cho, Yoshua Bengio (2014) · https://arxiv.org/abs/1409.0473

arXiv v7 · [[category-3]] 번역 및 생성 · [[concept-1]] 어텐션 · [[concept-2]] 순환 신경망 · [[concept-6]] 인코더-디코더 · [[concept-4]] 장기 의존성

## 방법
영어-프랑스어 병렬 말뭉치로 학습한 양방향 RNN 인코더와 디코더를 결합하고, 디코딩 시 각 타깃 단어마다 소스 전체에 대한 소프트 정렬 가중치를 계산해 문맥 벡터를 만드는 어텐션 기반 RNN 번역 모델(RNNsearch)을 제안했다. 분류·검색식 정렬을 직접 학습하며, 최대우도 학습과 Adadelta/SGD, 빔 서치로 번역을 생성한다.

## 논지
고정 길이 벡터에 전체 문장을 압축하는 기존 인코더-디코더는 긴 문장에 병목이 되므로, 단어별로 소스의 관련 부분을 선택하는 어텐션을 넣으면 번역 성능이 크게 향상되고 긴 문장에 더 강해진다.

## 근거 · 1쪽
기존 방식은 소스 문장을 고정 길이 벡터로 압축해야 하므로 긴 문장에서 성능이 떨어지는 병목이 있으며, 저자는 각 타깃 단어마다 소스의 관련 위치를 소프트하게 검색하는 확장된 인코더-디코더를 제안한다.

https://arxiv.org/pdf/1409.0473#page=1

## 근거 · 8쪽
저자는 다른 작업에서는 모든 소스 단어와 타깃 단어에 대한 가중치를 계산해야 하므로 이 접근의 적용성이 제한될 수 있다고 말한다.

https://arxiv.org/pdf/1409.0473#page=8

## 서지와 논증 관계
[[work-w2133564696]]

- [[relation-17]] · 판단 유보 · 판단 유보 ← [[work-w1816313093]]
- [[relation-24]] · 검토 동의 · 문헌 소개 → [[work-w1815076433]]
- [[relation-26]] · 판단 유보 · 문헌 소개 → [[work-w2130942839]]
- [[relation-32]] · 판단 유보 · 판단 유보 ← [[work-w3040573126]]
- [[relation-33]] · 판단 유보 · 보완 ← [[work-w2966683369]]
- [[relation-34]] · 판단 유보 · 판단 유보 ← [[work-w2963542740]]
- [[relation-35]] · 판단 유보 · 지지 ← [[work-w3102816807]]
- [[relation-36]] · 판단 유보 · 판단 유보 ← [[work-w2964093309]]
- [[relation-52]] · 판단 유보 · 판단 유보 ← [[work-w3171649327]]
- [[relation-65]] · 판단 유보 · 판단 유보 ← [[work-w1793121960]]
- [[relation-66]] · 판단 유보 · 판단 유보 ← [[work-w1869752048]]
- [[relation-72]] · 판단 유보 · 관점 차이 → [[work-w1810943226]]

## 한계
소프트 정렬의 계산은 각 문장쌍마다 모든 소스-타깃 위치를 평가해야 해 부담이 있으며, 저자도 이 방식이 다른 작업으로 일반화될 때 제약이 될 수 있고 희귀어/미지어 처리가 남은 과제라고 밝힌다.

[[argument]]
