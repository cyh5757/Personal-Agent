---
name: relation-146
description: "판단 유보 · 판단 유보 · 색인 #31 → #29"
---

# 판단 유보 · 판단 유보 · 색인 #31 → #29

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성, 해석가능성

두 문헌 모두 attention을 다루지만, 한쪽은 sparsemax와 희소 분포를 제안하는 방법론 소개이고 다른 쪽은 NMT 성능과 정렬 품질을 보고하는 응용 결과라서, 주의 가중치가 예측 설명이 될 수 있는가라는 동일 질문에 대해 직접 대응하는 주장으로는 정렬되지 않는다.

## 논증을 제시한 글 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

희소한 주의 메커니즘과 sparsemax를 제안하고, 이와 같은 주의/활성화 설계가 모델 예측의 설명 가능성과 직접 연결된다고는 말하지 않는다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 비교 대상 · [[reading-27]]
Effective Approaches to Attention-based Neural Machine Translation

글로벌/로컬 주의 메커니즘이 기계번역 성능을 높이며, 주의가 소스 문장 일부에 초점을 둔다는 점을 보여 준다.

1412쪽 · https://aclanthology.org/D15-1166.pdf#page=1

## 독립 검토
제시된 두 문헌은 같은 ‘attention’ 주제를 다루지만, 한쪽은 sparsemax라는 희소 분포를 만드는 활성화/주의 메커니즘을 제안하는 방법론 소개이고, 다른 한쪽은 전역/국소 attention이 기계번역 성능을 높인다는 응용 결과를 보고합니다. 따라서 ‘주의 가중치가 모델 예측의 설명이 될 수 있는가’라는 동일한 설명성 질문에 대해 직접 대응하는 주장으로 정렬되지 않습니다. 또한 어느 문헌도 상대 문헌의 특정 전제를 직접 반박하거나 옹호한다고 명시하지 않습니다.

## 남은 반론
가장 큰 한계는 둘 사이의 연결이 ‘attention’이라는 넓은 공통어뿐이라는 점입니다. sparsemax는 희소성 있는 확률/활성화 설계이고, 번역 논문은 성능 향상과 소스 단어 일부에 초점을 두는 구조를 보일 뿐, attention의 설명 가능성 자체를 검증·반박하는 직접 근거가 없습니다.

[[argument]] · [[escalations]]
