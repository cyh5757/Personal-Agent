---
name: reading-4
description: "Learning Word Vectors for Sentiment Analysis"
---

# Learning Word Vectors for Sentiment Analysis

Andrew L. Maas, Raymond E. Daly, Peter T. Pham, Dan Huang, Andrew Y. Ng, Christopher Potts (2011) · https://aclanthology.org/P11-1015.pdf

ACL Anthology · [[category-4]] 검증 방법론 · [[concept-13]] 특징 추출 · [[concept-3]] 충실성

## 방법
문서 집합과 감성 라벨이 붙은 문서를 함께 써서 단어 벡터를 학습하는 결합 목적함수를 만들고, 교대최적화로 단어 표현과 문서별 MAP 잠재변수를 번갈아 갱신한 뒤, 학습된 벡터를 선형 SVM 입력 특징으로 사용해 분류 성능을 비교했다.

## 논지
이 방법은 의미 정보만 학습하는 비지도 벡터보다 감성 정보를 더 잘 담은 단어 표현을 만들며, 영화 리뷰 감성 분류와 주관성 분류에서 기존 대안들보다 더 좋은 특징을 제공한다는 결과를 보였다. 또한 라벨된 데이터가 적을 때도 많은 비라벨 데이터를 함께 쓰면 성능이 더 좋아진다고 주장한다.

## 근거 · 142쪽
저자들은 비지도 벡터가 감성 정보를 놓친다고 보고, 문서 수준 감성 라벨을 이용하는 혼합 모델로 단어 벡터에 의미와 감성을 함께 담겠다고 제안한다.

https://aclanthology.org/P11-1015.pdf#page=1

## 근거 · 148쪽
기존 2,000개 리뷰 데이터는 같은 영화의 중복 리뷰와 라벨 상관이 많아, 모델이 영화 고유 단어를 외워도 잘 보일 수 있다고 지적하고, 이를 줄이기 위해 더 큰 IMDB 데이터셋을 만든다.

https://aclanthology.org/P11-1015.pdf#page=7

## 서지와 논증 관계
[[work-w2113459411]]

- [[relation-3]] · 판단 유보 · 반박 ← [[work-w2968210605]]
- [[relation-36]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-37]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-183]] · 판단 유보 · 판단 유보 ← [[work-w4225323865]]
- [[relation-192]] · 판단 유보 · 판단 유보 ← [[work-w2171469118]]
- [[relation-193]] · 판단 유보 · 판단 유보 ← [[work-w2253795368]]

## 한계
작은 기존 데이터셋에서는 같은 영화의 반복 리뷰와 라벨 상관이 커서 성능이 과대평가될 수 있다는 한계를 지적하며, 그래서 더 큰 IMDB 데이터셋을 새로 만들어 평가했다. 다만 이 논문은 attention 설명 문제를 다루지 않으므로 해당 질문과 직접 연결되는 증거는 없다.

[[argument]]
