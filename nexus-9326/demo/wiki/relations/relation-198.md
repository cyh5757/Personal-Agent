---
name: relation-198
description: "판단 유보 · 판단 유보 · 색인 #17 → #12"
---

# 판단 유보 · 판단 유보 · 색인 #17 → #12

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성, 해석가능성

두 글 모두 attention weight만으로는 해석이 불충분하다고 보지만, 하나는 벡터 노름을 써서 ‘실제 더해지는 벡터’의 크기를 보자는 분석이고, 다른 하나는 layer 간 정보 흐름을 DAG로 근사해 token attention을 계산하는 방법이다. 따라서 같은 질문에 대한 보완적 접근이라는 점은 보이지만, Jain과 Wallace의 특정 전제에 대한 직접 반박이나 동일한 검증 명제의 독립적 지지로까지는 좁혀지지 않는다.

## 논증을 제시한 글 · [[reading-15]]
Attention is Not Only a Weight: Analyzing Transformers with Vector Norms

주의 가중치만 보는 기존 분석은 실제 정보 혼합을 충분히 반영하지 못하며, 입력 벡터와 변환까지 고려해야 한다고 본다.

294쪽 · https://www.jstage.jst.go.jp/article/jnlp/28/1/28_292/_pdf#page=3

## 비교 대상 · [[reading-11]]
Quantifying Attention Flow in Transformers

Transformer의 더 높은 층에서는 attention weights가 설명 프로브로 신뢰하기 어렵고, 이를 보정하는 사후적 방법으로 attention rollout과 attention flow를 제안한다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 최초 제안과 이견 · 조건 한정
두 문헌 모두 attention 가중치 단독 해석의 한계를 말하지만, 전자는 벡터 노름을 포함한 대안 지표를 통해 '혼합 정도' 분석의 정확성을 높인다고 범위를 좁혀 말하고, 후자는 encoder의 raw attention이 설명 프로브로 신뢰하기 어렵다는 일반적 문제를 제기하면서 보완적 후처리 방법을 제안한다. 따라서 같은 질문에 대한 직접 반박이나 동일한 정밀 주장이라기보다, attention 해석이 조건과 측정 방식에 따라 달라진다는 점을 보완적으로 제한하는 관계다.

두 문헌은 모두 attention 가중치만으로는 설명이 불충분할 수 있다는 점을 다루지만, 제시된 관계는 ‘qualifies’로 묶기에는 직접적 범위 제한이 아니라 서로 다른 보완적 분석 틀입니다. 앞 문헌은 가중치만 보면 실제 혼합 정도를 왜곡할 수 있으므로 벡터 노름을 포함해 측정해야 한다고 주장하고, 뒤 문헌은 raw attention을 설명 프로브로 신뢰하기 어렵다고 보고 attention rollout/flow라는 사후 근사법을 제안합니다. 따라서 같은 질문에 대한 보완적 접근으로는 읽히지만, 한쪽이 다른 쪽의 주장 범위를 명시적으로 제한한다고 볼 근거는 부족합니다.

## 독립 검토
두 글은 모두 attention weight만으로 설명을 보기에 부족하다는 문제의식을 공유하지만, 한쪽은 벡터 노름으로 실제 더해지는 벡터 크기를 보정하는 방법이고 다른 쪽은 DAG 기반으로 층간 정보 흐름을 근사하는 방법이라 동일한 검증 명제의 독립적 지지로 묶기 어렵습니다.

## 남은 반론
다만 경계는 분명합니다: 두 글 모두 raw attention의 한계를 다루지만, 하나는 입력 벡터·변환을 고려한 혼합량 분석이고 다른 하나는 higher layer의 token attention 재계산이므로, Jain과 Wallace의 특정 전제나 후속 검증과의 직접 대응은 이 발췌만으로는 불충분합니다.

[[argument]] · [[escalations]]
