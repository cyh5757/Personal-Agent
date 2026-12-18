---
name: relation-201
description: "판단 유보 · 판단 유보 · 색인 #25 → #48"
---

# 판단 유보 · 판단 유보 · 색인 #25 → #48

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 해석가능성

두 문서는 모두 attention 해석의 한계를 다루지만, 하나는 LSTM 계열에서 attention이 설명으로 실패할 수 있다는 조건부 주장이고 다른 하나는 단지 상관적 분석이며 예측 설명을 시도하지 않는다고 밝힐 뿐이라 직접적인 지지·반박 관계로 정렬하기 어렵다. 범위를 맞춘 공통 명제는 있으나, target에는 Jain과 Wallace 또는 Wiegreffe와 Pinter에 대한 직접 인용이나 명시적 반박이 없어 지정된 관계 유형을 확정할 근거가 부족하다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

주의 분포는 숨은 상태가 유사한 상황에서 의미가 약해질 수 있으며, 본 모델에서는 주의가 충실하거나 그럴듯한 설명이 되지 않을 수 있다고 주장한다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 비교 대상 · [[reading-43]]
BERTology Meets Biology: Interpreting Attention in Protein Language Models

주의 가중치 분석은 인과를 입증하지 않으며, 예측을 설명하려는 목적도 아니라고 밝힌다.

1쪽 · https://arxiv.org/pdf/2006.15222#page=1

## 독립 검토
제시된 두 발췌문만으로는 지정한 관계를 확정할 수 없습니다. 왼쪽 발췌문은 LSTM 기반 인코더에서 attention이 ‘충실한(faithful) 설명도, 그럴듯한(plausible) 설명도 될 수 없다’고 주장하지만, 오른쪽 발췌문은 단지 단백질 Transformer에서 attention과 hidden-state 표현을 함께 분석하고 구조적 성질을 드러낸다고 말할 뿐, attention이 예측 설명이 아니라고 하거나 Jain과 Wallace의 전제를 직접 반박하지는 않습니다. 따라서 이는 같은 질문 주변의 다른 연구일 뿐, 보강·지지·직접 반박으로 정렬되지 않으며 현재 자료로는 unresovled가 맞습니다.

## 남은 반론
가장 큰 한계는 target 쪽에 ‘attention 가중치는 인과를 입증하지 않는다’ 또는 ‘설명을 목적으로 하지 않는다’는 명시적 입장과, source 쪽에 이를 겨냥한 직접 반박 대상이 전혀 제시되지 않는다는 점입니다. 또한 source의 결론은 LSTM의 고유 조건(높은 conicity) 하에서의 한계로 제한되어 있어, 일반적 attention 설명 가능성에 대한 직접 증거로 일반화하기 어렵습니다.

[[argument]] · [[escalations]]
