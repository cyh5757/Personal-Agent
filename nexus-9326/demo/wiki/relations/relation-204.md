---
name: relation-204
description: "조건 한정 · 검토 동의 · 색인 #37 → #25"
---

# 조건 한정 · 검토 동의 · 색인 #37 → #25

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성

위 출처는 attention의 설명 가능성을 둘러싼 일반적 논쟁과 사실확인에서의 지속적 사용을 말하고, 대상 출처는 충실한 설명의 조건을 명시한 뒤 LSTM 기반 인코더라는 특정 조건에서는 그 조건을 만족하지 못한다고 한정한다. 따라서 일반적 가능성을 다투기보다, 특정 모델 조건에서의 한계를 부연하는 관계로 보는 것이 가장 구체적이다.

## 논증을 제시한 글 · [[reading-35]]
The state of human-centered NLP technology for fact-checking

주의깊은 해석 가능성에 대한 논쟁이 있어도, 사실확인에서 attention 기반 설명은 여전히 널리 쓰인다.

12쪽 · https://arxiv.org/pdf/2301.03056#page=12

## 비교 대상 · [[reading-23]]
Towards Transparent and Explainable Attention Models

attention 분포는 높은 attention 가중치가 모델 예측에 더 큰 영향을 뜻할 때 충실한 설명이 될 수 있다고 정의되며, 본 논문은 LSTM 인코더에서는 그런 설명이 될 수 없다고 본다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 독립 검토
두 출처는 같은 질문(주의 가중치가 예측 설명이 될 수 있는가)을 다룹니다. 첫 출처는 attention이 설명의 신뢰성에 대한 논쟁이 있음에도 사실확인에서 여전히 널리 쓰인다고 보고하여, 적용 맥락과 사용 현황을 제시합니다. 둘째 출처는 faithful explanation의 조건을 ‘더 높은 attention weight가 예측에 더 큰 영향’을 뜻하는 것으로 정의한 뒤, LSTM 기반 인코더에서는 이러한 faithful 설명도, plausible 설명도 제공할 수 없다고 직접 주장합니다. 따라서 둘째 출처는 attention 설명의 일반 가능성을 부정하기보다, 특정 조건(LSTM 기반 인코더)에서 그 조건이 성립하지 않음을 한정하는 진술로 읽는 것이 타당합니다.

## 남은 반론
첫 출처는 ‘논쟁이 있다’와 ‘널리 쓰인다’를 말할 뿐, faithful 설명의 정의나 LSTM 인코더의 한계를 직접 검증하지는 않습니다. 둘째 출처도 현재 발췌문만으로는 왜 LSTM 기반 인코더에서 그런 설명이 불가능한지의 근거(고니시티, 무작위 순열 실험 등)를 완전하게 제시하지 못하며, ‘can neither provide’는 강한 일반화일 수 있어 조건 의존성을 더 엄밀히 확인해야 합니다.

[[argument]] · [[escalations]]
