---
name: relation-147
description: "판단 유보 · 판단 유보 · 색인 #17 → #31"
---

# 판단 유보 · 판단 유보 · 색인 #17 → #31

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성, 해석가능성

두 문서는 모두 attention 관련 방법을 다루지만, 하나는 가중치 해석의 문제와 벡터 노름 기반 분석을 제안하고 다른 하나는 sparsemax라는 활성화 함수와 분류 손실을 제안하므로 같은 질문에 대한 직접 비교가 되지 않는다. 따라서 전제에 대한 직접 반박, 지지, 보완 관계로 정렬할 근거가 부족하다.

## 논증을 제시한 글 · [[reading-15]]
Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

주의 가중치만 관찰하는 기존 방법이 입력 벡터와 변환의 효과를 무시해 실제 혼합 정도를 잘못 해석할 수 있다고 본다.

294쪽 · https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf#page=3

## 비교 대상 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

Sparsemax는 softmax보다 희소한 확률을 출력하는 새로운 활성화 함수이며, 역전파가 가능한 네트워크에서 쓸 수 있도록 자코비안을 효율적으로 계산하는 방법과 매끄럽고 볼록한 손실을 제안한다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 독립 검토
두 문서는 같은 질문을 직접 비교하는 관계로 정렬되지 않습니다. 좌측 문서는 주의 가중치만 보는 해석이 입력 벡터와 변환 효과를 무시해 실제 혼합 정도를 왜곡할 수 있다고 문제 제기하고, 벡터 노름 기반의 분석법을 제안합니다. 우측 문서는 sparsemax라는 새 활성화 함수와 그 자코비안, 손실을 제안할 뿐이며, 좌측의 문제 제기나 ‘주의 가중치가 설명이 될 수 있는가’라는 전제에 대한 직접 반박을 담고 있지 않습니다.

## 남은 반론
가장 큰 한계는 우측 문헌이 attention 해석 가능성 논쟁에 대한 직접적인 입장 표명 없이, 별도의 활성화 함수와 학습 목적을 제안하는 데 그친다는 점입니다. 따라서 보완·반박·지지 중 어느 관계도 이 두 발췌만으로는 성립하지 않으며, 조건을 바꾼 후속 검증 근거도 여기에는 포함되어 있지 않습니다.

[[argument]] · [[escalations]]
