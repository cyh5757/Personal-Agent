---
name: relation-148
description: "판단 유보 · 판단 유보 · 색인 #31 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #31 → #20

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성, 해석가능성

두 발췌는 서로 다른 문제와 방법을 다루며, attention 가중치가 예측 설명이 될 수 있는지에 대한 Jain과 Wallace·Wiegreffe와 Pinter의 논점과 직접 대응하는 주장이나 반박을 담고 있지 않다. 따라서 정밀한 관계를 특정할 근거가 부족하다.

## 논증을 제시한 글 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

이 문헌은 sparsemax라는 희소 확률을 내는 대체 활성화함수를 제안하고, 그 야코비안을 효율적으로 계산해 학습에 쓰는 방법을 보인다고 말한다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 비교 대상 · [[reading-18]]
Teaching Machines to Read and Comprehend

이 문헌은 읽기 이해 모델을 위한 대규모 감독 학습 데이터를 구축하는 방법을 제안하고, CNN과 Daily Mail 기사-요약 쌍으로 코퍼스를 만든다고 말한다.

2쪽 · https://arxiv.org/pdf/1506.03340#page=2

## 독립 검토
제시된 두 발췌는 각각 sparsemax 제안/야코비안 계산과 읽기이해용 감독 데이터 구축을 다루며, attention 가중치의 설명 가능성(Jain·Wallace, Wiegreffe·Pinter)과는 직접 연결되는 주장이나 반박을 담고 있지 않습니다. 따라서 두 문헌 사이에 제안된 관계는 정밀하게 대조·지지·반박으로 분류할 근거가 없습니다.

## 남은 반론
가장 큰 한계는 질문이 요구하는 ‘Jain과 Wallace의 주장, Wiegreffe와 Pinter의 직접 반박, 후속 연구의 조건 조정’이 이 두 발췌 어디에도 나타나지 않는다는 점입니다. 특히 source는 sparsemax와 학습 손실/야코비안 계산을 말할 뿐 attention이 예측 설명인지에 대한 입장을 제시하지 않고, target도 뉴스 기사-요약 쌍으로 읽기이해 코퍼스를 만드는 방법만 설명합니다.

[[argument]] · [[escalations]]
