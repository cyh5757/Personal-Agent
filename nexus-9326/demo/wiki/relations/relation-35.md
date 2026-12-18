---
name: relation-35
description: "판단 유보 · 판단 유보 · 색인 #18 → #3"
---

# 판단 유보 · 판단 유보 · 색인 #18 → #3

비교 대상으로 고른 이유 · 직접 인용

두 문헌은 모두 내부 메커니즘이 특정 구조나 정보를 담을 수 있게 되는 조건을 다루지만, 한쪽은 attention이 통사 구조를 반영·해독하는 조건을 실험한 NLP 논문이고, 다른 쪽은 recurrent network의 vanishing/exploding gradient를 해결하는 메모리 구조 논문이다. 제시된 발췌만으로는 attention 가중치가 모델 예측의 설명이 될 수 있는가라는 동일한 시험 가능한 전제를 직접 비교할 수 없고, Jain과 Wallace의 주장이나 Wiegreffe와 Pinter에 대한 직접 반박도 포함되어 있지 않다. 따라서 관계는 구체적 정합성보다 주제적 유사성에 그쳐 확정할 수 없다.

## 논증을 제시한 글 · [[reading-16]]
Attention Can Reflect Syntactic Structure (If You Let It)

최근 논쟁에 답하려고, 파라미터를 일부 고정한 채 mBERT를 구문 파싱 목표로 미세조정했더니 attention 패턴이 더 투명하게 구조를 담게 되었고, attention 가중치는 명시적 통사 주석이 있을 때 더 잘 해독된다고 본다.

3031쪽 · https://aclanthology.org/2021.eacl-main.264.pdf#page=1

## 비교 대상 · [[reading-3]]
Long Short-Term Memory

오래된 recurrent network의 문제는 역전파 오차가 시간에 따라 소실되거나 폭주한다는 것이며, LSTM은 이를 막아 1000 step가 넘는 긴 시간 지연도 학습할 수 있다고 주장한다.

1736쪽 · https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=2

## 최초 제안과 이견 · 판단 유보
두 발췌문은 모두 모델의 내부 메커니즘이 특정 구조를 잘 반영하거나 장기 의존성을 처리할 수 있다는 점을 말하지만, 하나는 attention의 설명 가능성과 관련된 조건부 실험 결과이고 다른 하나는 LSTM의 장기 시간 지연 학습 능력에 관한 별개의 주장이라 직접 비교 가능한 같은 명제쌍으로 정렬하기 어렵다.

두 발췌문은 모두 신경망 내부 경로가 구조적/장기 의존성을 포착할 수 있다는 점을 말하지만, 전자는 attention 메커니즘의 구조 반영 가능성을 보여주는 2021년 실험 결과이고 후자는 LSTM의 장기 지연 학습 능력을 제안하는 1997년 방법론 설명입니다. 따라서 제시된 명제쌍은 동일한 주장에 대한 직접 비교나 반박 관계로 정렬되지 않으며, 주어진 근거만으로는 요청한 ‘직접 반박’ 또는 ‘후속 연구의 조건부 검증’ 관계를 확정할 수 없습니다.

## 독립 검토
두 발췌는 각각 attention의 통사 구조 반영 가능성과 LSTM의 긴 시간 지연 학습을 다루지만, 같은 시험 가능한 전제에 대한 직접 비교나 상호 검증 관계가 제시되지 않습니다.

## 남은 반론
한쪽은 attention 해석 가능성, 다른 한쪽은 recurrent network의 gradient 문제로 대상이 달라서, attention 가중치 설명력에 대한 직접적 근거로 일반화하는 경계가 넘습니다.

[[argument]] · [[escalations]]
