---
name: relation-3
description: "반박 · 판단 유보 · 색인 #1 → #4"
---

# 반박 · 판단 유보 · 색인 #1 → #4

비교 대상으로 고른 이유 · 직접 인용

좌측은 우측 논문의 성능·표현 학습 주장에 대한 직접 반박이 아니다. 좌측은 Jain and Wallace의 ‘attention is not explanation’에 대한 논의를 제기하고, 설명 가능성 판단의 전제와 테스트를 비판한다고 말할 뿐, 우측의 word vector 감정 분류 모델의 핵심 주장(감정 표현과 분류 성능)에 대해 직접 반대하거나 그 추론을 부정하지 않는다. 따라서 둘의 관계는 특정 주장 수준에서 정렬되지 않아 refutes가 아니라 unresolved이다.

## 논증을 제시한 글 · [[reading-1]]
Attention is not not Explanation

해당 논문은 ‘attention is not explanation’이라는 기존 주장의 전제와 추론을 문제 삼으며, attention이 설명으로 쓰일 수 있는지 여부는 설명의 정의와 모델의 다른 요소까지 고려해야 한다고 직접 이의제기한다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 비교 대상 · [[reading-4]]
Learning Word Vectors for Sentiment Analysis

문서 수준의 sentiment polarity 라벨을 이용해 학습한 모델은 감정 분류 성능을 높이며, 이 표현은 감정 정보와 문서 의미 정보를 함께 담을 수 있다.

142쪽 · https://aclanthology.org/P11-1015.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 발췌문은 각각 attention의 설명 가능성 논의와 감성 분석용 단어 벡터 모델 소개를 담지만, 서로 직접 비교되는 동일한 주장이나 반박/지지 관계를 형성하지 않는다. 따라서 범위와 질문이 달라 가장 보수적으로는 관련성만 있을 뿐 관계는 특정할 수 없다.

제시된 두 발췌문은 서로 다른 문제를 다룹니다. SOURCE는 attention이 모델 예측의 설명이 될 수 있는지에 대한 논의를 도입하는 문헌이고, TARGET는 영화 리뷰 감성 분석용 단어 벡터 학습 모델과 대규모 데이터셋을 소개하는 문헌입니다. SOURCE가 TARGET의 입장이나 주장 자체를 보고하지도 않고, TARGET도 SOURCE의 논지에 응답하지 않습니다. 따라서 관계는 특정할 수 없고 'unresolved'가 맞습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 좌측은 ‘Attention is not Explanation’의 전제와 테스트를 직접 문제 삼는 반박이지만, 우측은 문서 수준 감성 라벨로 word vector를 학습해 감성 분류를 개선하는 별도 주장이라 동일한 시험 가능한 명제로 정렬되지 않습니다.

## 남은 반론
우측의 성능·표현 학습 주장은 attention 설명가능성의 전제나 추론에 대한 직접 이의제기가 아니므로, 이 연결은 대상 주장의 범위를 넘어선 해석일 수 있습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

인용된 부분은 Wiegreffe와 Pinter가 다른 작업들의 데이터셋과 분류 성능을 나열하는 맥락이며, TARGET인 Maas et al.의 논문에 대한 직접적 주장이나 평가가 아니다.

가장 강한 반독해는 SOURCE가 단지 IMDB를 같은 과제로 사용해 성능을 다시 계산했을 뿐, TARGET의 데이터셋 소개·벤치마크 기여에 대한 독립적 증거나 반증은 아니라는 점이다. 성능 수치가 있어도 TARGET의 데이터셋 성격이나 소개 취지를 직접 지지하지는 않는다.
