---
name: reading-10
description: "Parallel Attention Mechanisms in Neural Machine Translation"
---

# Parallel Attention Mechanisms in Neural Machine Translation

Julian Richard Medina, Jugal Kumar Kalita (2018) · https://arxiv.org/abs/1810.12427

arXiv v1 · [[category-4]] 효율성과 확장성 · [[concept-1]] 어텐션 · [[concept-3]] 트랜스포머 · [[concept-5]] 병렬화 · [[concept-6]] 인코더-디코더

## 방법
트랜스포머의 인코더 쪽에 있던 직렬적 적층을 여러 병렬 인코딩 가지로 바꾸고, 그 결과를 합산·연결·후속 어텐션으로 결합한 변형 구조(APA, ACPA, AAPA)를 IWSLT 2014와 WMT 데이터로 비교 평가했다. BLEU와 단일 GPU 런타임을 함께 측정했고, 동일한 옵티마이저·손실·에폭 설정을 유지했다.

## 논지
인코더의 순차 연산을 병렬화하면 학습 시간을 줄이면서도 번역 성능을 유지하거나 더 높일 수 있으며, 실제로 AAPA는 IWSLT 2014에서 기준 트랜스포머보다 높은 BLEU를 보였고 EN-DE, EN-FR에서 새로운 최고 성능을 주장한다.

## 근거 · 1쪽
저자는 트랜스포머의 순차적 어텐션 모듈을 병렬 모듈로 바꿔 학습 시간을 줄이고 BLEU를 높이겠다고 제안하며, 영어-독일어와 영어-프랑스어 번역에서 새로운 최고 성능을 주장한다.

https://arxiv.org/pdf/1810.12427#page=1

## 근거 · 6쪽
실험 결과 병렬화한 모델은 검증 손실이 더 낮고 BLEU가 더 높았지만, 단일 GPU에서 훈련 시간은 약간 더 길 수 있었고, 브랜치 수를 줄이면 성능을 유지하면서 런타임을 선형적으로 줄일 수 있다고 보고한다.

https://arxiv.org/pdf/1810.12427#page=6

## 서지와 논증 관계
[[work-w2898627924]]

- [[relation-9]] · 판단 유보 · 판단 유보 → [[work-w2626778328]]
- [[relation-22]] · 검토 동의 · 지지 → [[work-w2767989436]]
- [[relation-53]] · 판단 유보 · 지지 ← [[work-w3040573126]]
- [[relation-61]] · 판단 유보 · 문헌 소개 ← [[work-w2964093309]]
- [[relation-63]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-70]] · 판단 유보 · 판단 유보 ← [[work-w3030520226]]

## 한계
병렬 인코더가 IWSLT에서는 성능 향상을 보였지만, WMT에서는 기준 트랜스포머와 비슷한 수준이었고 일부 설정에서는 오히려 더 느렸다. 또한 저자들도 주석 달기에서 후속으로 각 어텐션 가지가 서로 다른 초점을 학습하는 이유와 최종 가지의 약한 가중치가 왜 생기는지 추가 연구가 필요하다고 언급한다.

[[argument]]
