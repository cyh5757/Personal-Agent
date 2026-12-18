---
name: relation-70
description: "지지 · 검토 동의 · 색인 #28 → #14"
---

# 지지 · 검토 동의 · 색인 #28 → #14

비교 대상으로 고른 이유 · 직접 인용

두 연구 모두 attention의 설명력을 검증하는 별도 실험/논증을 통해 동일한 핵심 명제, 즉 attention 가중치는 출력에 대한 신뢰할 만한 설명을 보장하지 않는다는 결론을 지지한다. 왼쪽은 interventionist 인과 설명 기준으로 attention 조작이 다른 변수 고정하에 이루어지지 않으므로 attention만으로 인과적 설명이 성립하지 않는다고 본다. 오른쪽은 다양한 NLP 과제에서 attention과 중요도 지표의 상관이 약하고, 대체 attention 분포가 같은 예측을 낳는다는 경험적 결과로 attention heatmap을 설명으로 쓰기 어렵다고 보인다. 차이는 왼쪽이 인과적 설명의 불가능성을 철학적으로 주장하고 오른쪽이 경험적 불일치와 대체 가능성을 보인다는 점이지만, 둘 다 attention weights alone are not reliable explanations라는 제한된 공통 결론은 뒷받침한다.

## 논증을 제시한 글 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

attention 가중치만으로는 모델 예측의 인과적 설명을 정당화할 수 없으며, 예측을 유지하는 다른 attention 분포가 존재한다는 점에서 attention은 설명으로 취급하기 어렵다

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 비교 대상 · [[reading-13]]
Attention is not Explanation

표준 attention 가중치는 중요도와 일관되게 맞지 않고, 서로 다른 attention 분포도 동일한 예측을 만들 수 있으므로 attention heatmap은 의미 있는 설명으로 보기 어렵다

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 최초 제안과 이견 · 문헌 소개
왼쪽은 후속 저자가 오른쪽 논문의 문제제기를 요약해, 주의 가중치의 설명력에 대한 오른쪽의 핵심 주장을 보고한다. 그러나 왼쪽은 오른쪽의 전제를 직접 반박하기보다 그 비판을 확대·재구성하는 쪽이어서, 여기서는 인용된 입장 관계만 확인된다. 따라서 직접 반박(refutes)이나 독립적 동일 결론(supports)보다 reports가 가장 정확하다.

왼쪽 문헌은 Jain과 Wallace를 직접 반박하기보다, 주의 조작이 Woodward식 인과 설명의 조건을 충족하지 못한다는 별도의 근거를 제시해 ‘attention is not explanation’을 더 넓게 주장합니다. 따라서 오른쪽의 구체 주장(서로 다른 주의 분포가 같은 예측을 낳아 표준 attention은 설명이 아님)과의 관계는 직접 반박이 아니라 보고 수준으로만 정리할 수 있습니다.

## 독립 검토
양쪽 모두 attention 가중치가 설명으로 신뢰되기 어렵다는 결론을 직접 지지하지만, 왼쪽은 철학적·인과적 해석을 제시한 반면 오른쪽은 여러 NLP 과제에서 상관 저하와 대체 attention 분포의 동일 예측을 실험으로 보였다. 즉 실제 결과 수준에서 같은 좁은 명제에 대해 각각 독립적 근거를 제공한다.

## 남은 반론
다만 왼쪽은 구체적 상관/대체분포 실험을 제시하지 않고 인과 설명의 불가능성을 일반론으로 논증한 것이며, 오른쪽도 인과 설명 자체를 직접 부정하기보다 특정 표준 attention의 중요도 불일치와 예측 보존 사례를 보인 것이다. 따라서 공통 결론은 넓게만 성립하고, 동일한 엄밀한 인과 명제로 완전히 일치한다고 보기는 어렵다.

[[argument]] · [[escalations]]

## 지지 범위
두 논문의 자체 결과가 같은 명제를 어느 범위까지 지지하는지 검토했습니다.
