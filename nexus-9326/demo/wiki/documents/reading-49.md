---
name: reading-49
description: "Attention Interpretability Across NLP Tasks"
---

# Attention Interpretability Across NLP Tasks

Shikhar Vashishth, Shyam Upadhyay, Gaurav Singh Tomar, Manaal Faruqui (2019) · https://arxiv.org/abs/1909.11218

arXiv v1 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-8]] 조건부 검증

## 방법
다양한 NLP 과제에서 attention을 단일 문장, 문장쌍, 생성, self-attention 모델로 나눠 비교 실험했다. attention을 uniform/random/permute로 바꾸며 정확도·BLEU·TVD·JS 변화를 측정하고, 일부 사례는 사람 주석으로 검토했다.

## 논지
single sequence 분류에서는 attention을 바꿔도 예측 변화가 작아 설명으로 보기 어렵지만, pair sequence와 생성 과제에서는 attention이 예측에 필수적이라 가중치가 특징 중요도와 더 잘 맞고 설명으로 해석될 수 있다는 조건부 결론을 제시한다. 또 self-attention 모델에서는 attention 교란이 전반적으로 큰 성능 저하를 일으킨다고 본다.

## 근거 · 1쪽
single sequence에서는 attention을 uniform으로 두어도 성능이 거의 유지되어, 이 계열 과제에서는 attention 해석이 정확하지 않을 수 있다고 본다. 반면 NLI와 NMT에서는 uniform attention이 성능을 크게 떨어뜨려, 이런 과제에서는 attention 해석이 더 타당하다고 주장한다.

https://arxiv.org/pdf/1909.11218#page=1

## 근거 · 9쪽
결론에서 저자는 attention 가중치가 예측에 필수적이고 단순한 게이팅으로 환원되지 않을 때에만 설명으로 해석될 수 있다고 정리한다. 즉, 설명 가능성은 모든 과제에 보편적이지 않고 조건부라고 본다.

https://arxiv.org/pdf/1909.11218#page=9

## 서지와 논증 관계
[[work-w2977162702]]

- [[relation-91]] · 검토 동의 · 조건 한정 ← [[work-w4285175926]]
- [[relation-111]] · 판단 유보 · 판단 유보 ← [[work-w3030406438]]
- [[relation-115]] · 판단 유보 · 문헌 소개 ← [[work-w3037620288]]
- [[relation-116]] · 판단 유보 · 판단 유보 ← [[work-w3092292656]]
- [[relation-119]] · 판단 유보 · 판단 유보 ← [[work-w2968210605]]
- [[relation-161]] · 판단 유보 · 문헌 소개 ← [[work-w4308504405]]
- [[relation-188]] · 검토 동의 · 조건 한정 ← [[work-w3006881356]]
- [[relation-189]] · 검토 동의 · 관점 차이 ← [[work-w3115320986]]
- [[relation-208]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-220]] · 판단 유보 · 판단 유보 ← [[work-w3125508822]]

## 한계
attention의 설명 가능성은 과제와 구조에 의존하며, single sequence에서는 게이팅처럼 작동해 설명력이 약하다. 또한 저자들도 사람 평가는 대표 표본에 대한 제한적 수동 평가였고, 결론은 특정 태스크와 모델들에 한정된다.

[[argument]]
