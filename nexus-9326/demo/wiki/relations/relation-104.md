---
name: relation-104
description: "판단 유보 · 판단 유보 · 색인 #47 → #28"
---

# 판단 유보 · 판단 유보 · 색인 #47 → #28

비교 대상으로 고른 이유 · 직접 인용

두 글은 모두 ‘개입의 해석 가능성’과 ‘인과적 설명’ 문제를 다루지만, 한쪽은 attention weights가 설명이 될 수 없다는 논지이고 다른 쪽은 concept erasure/스크러빙의 개입 정밀도와 해석 한계를 말한다. 주어진 발췌에는 attention에 대한 직접 반박, Jain과 Wallace의 전제, 또는 Wiegreffe와 Pinter의 조건부 수정이 명시되지 않으며, 후속 연구가 attention 설명의 전제를 직접 검증한 내용도 없다. 따라서 동일한 testable premise로 정렬할 근거가 부족해 관계는 unresolved이다.

## 논증을 제시한 글 · [[reading-42]]
LEACE: Perfect linear concept erasure in closed form

단순히 attention 가중치만으로는 모델 행동의 인과적 설명을 만들 수 없고, 주어진 조건에서는 attention 기반 설명이 설명으로서 성립하지 않는다고 본다.

10쪽 · https://arxiv.org/pdf/2306.03819#page=10

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

선형 개념 제거로부터, 어떤 개념을 지우는 개입의 효과를 해석할 때 개입 방식에 따라 인과효과를 과대추정할 수 있으며, 더 정교한 개입은 더 ‘수술적’일 수 있다고 본다.

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌 모두 설명 가능성과 개입의 해석을 다루지만, 하나는 개념 소거의 효율성과 부작용 최소화에 관한 것이고 다른 하나는 attention 가중치의 설명력 자체에 대한 철학적 주장이라서 같은 정밀한 명제에 대한 직접 비교가 불가능하다. 또한 주어진 발췌문에는 Jain·Wallace, Wiegreffe·Pinter, 또는 그 전제에 대한 직접 반박과 후속 조건 검증이 명시되어 있지 않아, 지지·반박·수정 관계를 확정할 근거가 없다.

두 발췌문은 서로 다른 질문을 다룹니다. 첫 문헌은 LEACE가 임베딩에서 특정 개념을 가능한 한 덜 훼손하면서 제거하는 방법을 제시하며, 둘째 문헌은 attention 가중치만으로는 텍스트에 대한 인과적 설명이 불가능하다고 주장합니다. 그러나 첫 문헌에는 attention 설명에 대한 입장, Jain·Wallace의 주장, 또는 Wiegreffe·Pinter의 직접 반박이 전혀 나타나지 않아, 주어진 source_claim과 target_claim 사이의 지지·반박·수정 관계를 확인할 수 없습니다.

## 독립 검토
두 발췌는 각각 attention의 비인과적 설명 한계와 concept erasure의 개입 정밀도/과대추정 가능성을 다루지만, 서로 같은 testable premise에 대한 직접 대응이 아니다. 특히 첫 글은 attention layers로부터 causal explanations가 불가능하다고 주장하고, 둘째 글은 linear concept erasure에서 SAL보다 LEACE가 더 surgical하다고 말할 뿐 attention 가중치에 대한 직접 반박이나 Jain-Wallace 전제에 대한 명시적 검토가 없다.

## 남은 반론
비교 범위는 ‘개입의 수술성’이라는 넓은 유사성에 머문다. attention 설명의 타당성과 linear concept erasure의 causal effect 추정은 대상 변수와 검증 기준이 달라, 한쪽의 결론을 다른 쪽에 그대로 옮길 수 없다.

[[argument]] · [[escalations]]
