---
name: relation-58
description: "판단 유보 · 판단 유보 · 색인 #15 → #12"
---

# 판단 유보 · 판단 유보 · 색인 #15 → #12

비교 대상으로 고른 이유 · 직접 인용

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-14]]
Is Attention Explanation? An Introduction to the Debate

attention 가중치 원형보다 누적/후처리된 attention 지표가 입력 토큰 중요도와 더 잘 맞을 수 있다

3890쪽 · https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 비교 대상 · [[reading-11]]
Quantifying Attention Flow in Transformers

원시 attention보다 rollout과 flow가 입력 토큰 중요도 점수와 더 높은 상관을 보이는 보조 해석 지표가 될 수 있다

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 최초 제안과 이견 · 지지
둘 다 attention 가중치를 그대로 설명으로 보지 않고, 변형·집계한 attention이 입력 중요도와 더 잘 정합할 수 있다는 제한된 명제를 지지한다. 왼쪽 논문은 여러 연구를 검토하며 raw attention의 한계를 제시하고, 특정 과제/조건에서는 설명으로 작동할 수 있는 방법들을 정리한다. 오른쪽 논문은 Transformer에서 attention rollout과 attention flow를 계산해 raw attention보다 ablation·gradient 기반 중요도와 상관이 높다고 보고한다. 다만 왼쪽은 종합 검토, 오른쪽은 특정 모델에서의 기법 제안이라 범위와 결론 강도는 다르다.

왼쪽은 문헌 검토 중 기존 실험을 요약해 raw attention과 기울기/leave-one-out 중요도 간 상관이 낮다고 보고하고, 오른쪽은 자체 실험에서 rollout/flow가 raw attention보다 ablation·gradient 중요도와 더 높은 상관을 보인다고 제시한다. 따라서 둘 다 원시 attention보다 후처리된 attention이 입력 토큰 중요도와 더 잘 맞을 수 있다는 제한된 명제를 지지한다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
