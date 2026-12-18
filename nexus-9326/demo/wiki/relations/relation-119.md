---
name: relation-119
description: "판단 유보 · 판단 유보 · 색인 #1 → #54"
---

# 판단 유보 · 판단 유보 · 색인 #1 → #54

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 조건부 검증, 충실성

설명의 정의를 다루는 첫 페이지 발췌문에 모델별 실험 결과가 없습니다.

## 논증을 제시한 글 · [[reading-1]]
Attention is not not Explanation

attention은 모든 경우에 일관된 설명은 아니지만, 예측에 실제로 기여하는 상황에서는 특징 중요도와 연결된 정보성 있는 신호를 담을 수 있다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 비교 대상 · [[reading-49]]
Attention Interpretability Across NLP Tasks

attention은 과제에 따라 다르며, 특히 모델 예측에 필수적인 경우에는 가중치가 특징 중요도와 더 잘 맞아 설명으로 해석될 수 있다.

1쪽 · https://arxiv.org/pdf/1909.11218#page=1

## 최초 제안과 이견 · 지지
공통의 좁은 결론은 attention의 설명 가능성이 조건부라는 점이다. 왼쪽은 일부 데이터셋에서 uniform attention도 성능 저하가 거의 없지만 다른 데이터셋에서는 진단용 MLP에서 학습된 attention이 더 잘 작동해 정보성을 보인다고 했다. 오른쪽은 분류에서는 바꿔도 영향이 작지만 NLI/NMT에서는 uniform attention이 성능을 크게 떨어뜨려 attention이 핵심 구성요소일 때 해석이 더 타당하다고 했다. 둘 다 attention이 항상 설명은 아니지만, 예측에 실질적으로 쓰일 때는 설명적 신호로 볼 여지가 있다는 점을 지지한다.

두 글 모두 attention의 해석 가능성이 과제와 모델에서의 역할에 따라 달라진다고 보며, 특히 attention을 고정하거나 제거했을 때 성능 변화가 작거나 커지는 관찰로 설명 가능성의 조건부성을 지지한다.

## 독립 검토
설명의 정의를 다루는 첫 페이지 발췌문에 모델별 실험 결과가 없습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
