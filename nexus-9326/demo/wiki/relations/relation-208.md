---
name: relation-208
description: "판단 유보 · 판단 유보 · 색인 #14 → #54"
---

# 판단 유보 · 판단 유보 · 색인 #14 → #54

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성

과제에 따라 달라지는 현상을 조건부로 해석한 논문과 일반 결론을 제시한 논문의 적용 범위가 다릅니다.

## 논증을 제시한 글 · [[reading-13]]
Attention is not Explanation

표준 attention 가중치는 입력 중요도를 일관되게 설명하지 못하며, 대체 attention 분포로도 비슷한 예측이 가능하다는 결과를 제시한다.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 비교 대상 · [[reading-49]]
Attention Interpretability Across NLP Tasks

attention이 예측에 필수적인 과제에서는 가중치가 특징 중요도와 더 잘 맞아 설명으로 해석될 수 있지만, 단순 분류에서는 attention을 바꿔도 예측 변화가 작아 설명성이 약하다는 조건부 결론을 제시한다.

1쪽 · https://arxiv.org/pdf/1909.11218#page=1

## 최초 제안과 이견 · 지지
공통으로 테스트되는 좁은 명제는 attention 가중치가 적어도 일부 NLP 과제에서 모델 출력과 무관한 장식이 아니라 예측에 의미 있는 신호를 담을 수 있는가이다. 좌측은 여러 과제에서 attention과 중요도 상관이 낮고 adversarial attention도 같은 예측을 낸다고 보여, 일반적으로는 설명이 아님을 주장한다. 우측은 과제별로 달라서 분류에서는 약하지만 NLI/NMT처럼 attention이 성능에 필수적인 경우에는 uniform attention이 성능을 크게 떨어뜨리고 attention이 중요도와 더 잘 맞는다고 보여, 제한된 조건에서 설명 가능성을 지지한다. 두 결과는 모두 전면적 일반화는 어렵지만, attention의 설명성은 과제와 모델 의존적이라는 공유된 제한적 결론을 뒷받침한다.

좌측은 여러 NLP 과제에서 attention 가중치와 중요도 지표의 불일치 및 대체 attention으로도 같은 예측이 가능함을 보여 일반적 설명성에 회의적이다. 우측은 분류에서는 uniform attention으로 성능 변화가 작지만 NLI/NMT에서는 성능이 크게 떨어져 attention이 과제에 따라 예측에 중요한 구성요소일 수 있음을 자체 실험으로 제시한다.

## 독립 검토
과제에 따라 달라지는 현상을 조건부로 해석한 논문과 일반 결론을 제시한 논문의 적용 범위가 다릅니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
