---
name: reading-44
description: "The elephant in the interpretability room: Why use attention as explanation when we have saliency methods?"
---

# The elephant in the interpretability room: Why use attention as explanation when we have saliency methods?

Jasmijn Bastings, Katja Filippova (2020) · https://aclanthology.org/2020.blackboxnlp-1.14/

ACL Anthology · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성

## 방법
설명 목적과 사용자(모델 개발자)를 먼저 특정한 뒤, attention 설명과 입력 saliency 방법을 비교하는 դիր장문이다. gradient, gradient×input, integrated gradients, LRP, occlusion 같은 saliency 기법을 개념적으로 정리하고, attention이 아닌 saliency가 그 목적에 더 직접적으로 맞는다고 논증한다.

## 논지
이 글의 핵심 주장은, 모델 개발자가 예측의 핵심 입력을 충실하게 알고자 할 때 attention 대신 입력 saliency 방법을 쓰는 편이 더 타당하며, attention을 설명으로 쓰려면 목표와 사용자를 명시해야 한다는 것이다.

## 근거 · 149쪽
저자는 attention이 입력 토큰 중요도 설명이라는 목표와 모델 개발자라는 사용자에 맞지 않으므로, 같은 목적이라면 saliency 방법이 더 적절하고 attention을 쓸 강한 이유가 없다고 주장한다.

https://aclanthology.org/2020.blackboxnlp-1.14.pdf#page=1

## 근거 · 152쪽
저자는 saliency에도 한계가 있다고 인정하며, occlusion류 방법은 입력을 훼손할 때 분포 밖 효과가 섞일 수 있고, 일부 saliency는 신뢰성이 낮거나 직관에 어긋나며, 토큰별 중요도만으로는 깊은 비선형 모델의 예측을 완전히 설명하기 어렵다고 적는다.

https://aclanthology.org/2020.blackboxnlp-1.14.pdf#page=4

## 서지와 논증 관계
[[work-w3092292656]]

- [[relation-90]] · 판단 유보 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-106]] · 검토 동의 · 문헌 소개 → [[work-w3030406438]]
- [[relation-116]] · 판단 유보 · 판단 유보 → [[work-w2977162702]]
- [[relation-179]] · 판단 유보 · 문헌 소개 ← [[work-w4396648991]]
- [[relation-180]] · 판단 유보 · 문헌 소개 ← [[work-w3021385998]]
- [[relation-181]] · 판단 유보 · 판단 유보 ← [[work-w3022265721]]

## 한계
저자도 saliency가 만능이라고 보지는 않으며, flat한 토큰별 중요도만으로는 깊은 비선형 모델의 예측 이유를 충분히 이해하기 어렵고, occlusion 기반 방법은 OOD 효과와 신뢰성 문제를 가질 수 있다고 인정한다. 또한 attention의 내부 역할 이해 자체는 여전히 유효한 연구 목표라고 밝힌다.

[[argument]]
