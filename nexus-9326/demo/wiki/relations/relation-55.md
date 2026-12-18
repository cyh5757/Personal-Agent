---
name: relation-55
description: "판단 유보 · 판단 유보 · 색인 #11 → #14"
---

# 판단 유보 · 판단 유보 · 색인 #11 → #14

비교 대상으로 고른 이유 · 직접 인용

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-10]]
A Primer in BERTology: What We Know About How BERT Works

attention 가중치만으로는 예측을 충분히 설명하기 어렵고, 특히 단일 헤드의 패턴은 전체 추론을 대표하지 못한다

5쪽 · https://arxiv.org/pdf/2002.12327#page=5

## 비교 대상 · [[reading-13]]
Attention is not Explanation

표준 attention 가중치는 입력 중요도와 잘 대응하지 않으며, 서로 다른 attention 분포도 같은 예측을 낼 수 있어 의미 있는 설명으로 보기 어렵다

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 최초 제안과 이견 · 지지
둘 다 attention을 해석적 설명으로 과신하면 안 된다는 같은 좁은 명제를 지지한다. 왼쪽은 BERT에서 self-attention이 special token 의존, 헤드 중복, 비선형 변환 때문에 개별 헤드만으로 전 과정을 설명할 수 없다고 정리한다. 오른쪽은 다양한 NLP 과제에서 attention과 중요도 지표의 상관이 약하고, 상이한 attention 분포가 동일 예측을 만들어 attention이 설명으로 신뢰하기 어렵다고 보인다. 대상·방법은 다르지만, attention weight가 예측의 충분한 설명이 아니라는 공통 결론을 뒷받침한다.

두 글 모두 attention 가중치가 예측의 충분한 설명이 아니라는 좁은 명제를 자체 결과로 지지한다. 왼쪽은 BERT 내부에서 많은 헤드가 의미 정보보다 special token에 치우치고, 개별 헤드만으로 전체 과정을 설명할 수 없다고 보고한다. 오른쪽은 여러 NLP 과제에서 attention이 중요도 지표와 잘 맞지 않고, 매우 다른 attention 분포도 같은 예측을 만들 수 있다고 실험적으로 보인다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
