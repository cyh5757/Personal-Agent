---
name: reading-19
description: "A large annotated corpus for learning natural language inference"
---

# A large annotated corpus for learning natural language inference

Samuel R. Bowman, Gabor Angeli, Christopher Potts, Christopher D. Manning (2015) · https://aclanthology.org/D15-1075/

ACL Anthology · [[category-4]] 검증 방법론 · [[concept-8]] 조건부 검증 · [[concept-7]] 반박 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성

## 방법
대규모 인간 주석 NLI 코퍼스(SNLI)를 새로 구축하고, 검증용 다중 주석과 학습/개발/시험 분할을 만든 뒤, 분류기·LSTM·전이학습 성능을 비교했다.

## 논지
이 논문은 이미지 캡션을 바탕으로 한 자연스러운 상황에서 57만 쌍 규모의 SNLI를 수집·검증함으로써, 기존보다 훨씬 큰 고품질 NLI 자원이 가능하며 이를 통해 단순한 특성 기반 분류기와 LSTM이 강한 성능을 낼 수 있고, SNLI에서 학습한 표현이 SICK로 전이될 때 기존 신경모델보다 크게 좋아진다고 주장한다.

## 근거 · 632쪽
570,152개의 문장쌍으로 된 SNLI를 소개하며, 이것이 같은 유형의 기존 자원보다 두 자릿수 규모로 크고, 인간이 만든 라벨을 가진 자유롭게 이용 가능한 자료라고 설명한다.

https://aclanthology.org/D15-1075.pdf#page=1

## 근거 · 640쪽
SNLI에서 학습한 LSTM 표현을 SICK에 전이하면 비증강 신경망 기준으로는 가장 좋은 성능을 내고, 기존 EOP 모델을 넘어서며 전체 최고치와도 근접하지만, 학습셋이 작은 RTE-3에는 같은 전이 방식이 통하지 않았다고 보고한다.

https://aclanthology.org/D15-1075.pdf#page=9

## 서지와 논증 관계
[[work-w1840435438]]

- [[relation-53]] · 판단 유보 · 판단 유보 ← [[work-w3098267758]]
- [[relation-63]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-93]] · 검토 동의 · 보완 → [[work-w1525961042]]
- [[relation-96]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-97]] · 검토 동의 · 문헌 소개 ← [[work-w7152006522]]
- [[relation-126]] · 판단 유보 · 판단 유보 ← [[work-w4389518250]]
- [[relation-127]] · 판단 유보 · 판단 유보 → [[work-w1983870751]]
- [[relation-128]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]

## 한계
저자들은 모델 평가가 2-분류 변환에 한정된 비교가 많고, RTE-3처럼 작은 훈련셋이나 장르가 다른 데이터에는 전이가 잘 되지 않았다고 밝힌다. 또한 이 말뭉치의 불일치는 자연어 추론의 본질적 모호성과 크라우드소싱의 한계를 반영한다고 인정한다.

[[argument]]
