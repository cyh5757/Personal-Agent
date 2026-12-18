---
name: reading-30
description: "\"Why Should I Trust You?\": Explaining the Predictions of Any Classifier"
---

# "Why Should I Trust You?": Explaining the Predictions of Any Classifier

Marco Túlio Ribeiro, Sameer Singh, Carlos Guestrin (2016) · https://arxiv.org/pdf/1602.04938

arXiv · 공개본 · [[category-1]] 모델 해석가능성 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성 · [[concept-11]] 신뢰성

## 방법
LIME로 입력 주변을 표본화해 해석가능한 모델을 국소적으로 맞추고, SP-LIME로 여러 예측 중 대표적이고 중복이 적은 사례를 서브모듈러 최적화로 고르는 방법을 제안한다.

## 논지
이 논문은 어떤 분류기든 설명할 수 있는 모델-불가지 설명 기법 LIME을 제시하고, 설명이 개별 예측의 신뢰 판단과 모델 전체의 신뢰 평가에 유용하다고 주장한다. 블록 2와 8에서 국소적으로 충실한 해석을 만들고, 블록 8과 41에서 대표 사례를 골라 전반적 이해를 돕는다고 정리한다.

## 근거 · 1쪽
저자들은 어떤 분류기나 회귀기라도 국소적으로 해석 가능한 모델로 근사해 설명하는 LIME을 제안하고, 대표 예측들을 중복 없이 고르는 SP-LIME도 함께 제안한다.

https://arxiv.org/pdf/1602.04938#page=1

## 근거 · 6쪽
실험에서 LIME 설명은 해석 가능한 분류기들의 실제로 중요한 특징을 90% 이상 회수해 모델에 충실했고, 이는 설명이 모델의 국소 행동을 잘 따른다는 결과로 보고된다.

https://arxiv.org/pdf/1602.04938#page=6

## 서지와 논증 관계
[[work-w2282821441]]

- [[relation-82]] · 판단 유보 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-112]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-113]] · 판단 유보 · 문헌 소개 ← [[work-w4308504405]]
- [[relation-144]] · 판단 유보 · 판단 유보 → [[work-w2122710056]]
- [[relation-149]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]
- [[relation-150]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]

## 한계
설명은 해석가능한 표현과 국소 선형 근사에 의존하므로, 매우 비선형이거나 선택한 표현이 인간에게 충분히 맞지 않는 경우에는 충분히 충실하지 않을 수 있다. 또한 블록 88-89에서 이미지에 대한 pick 단계와 다른 도메인에 대한 확장, 샘플 수와 계산 최적화는 향후 과제로 남겨 둔다.

[[argument]]
