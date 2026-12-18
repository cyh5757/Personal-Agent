---
name: relation-105
description: "문헌 소개 · 검토 동의 · 색인 #48 → #28"
---

# 문헌 소개 · 검토 동의 · 색인 #48 → #28

비교 대상으로 고른 이유 · 직접 인용

source는 target의 입장을 인용·요약하며 ‘nor to explain model predictions’라고 명시해 target의 문제제기를 보고하지만, source 자체가 그 주장에 독립적으로 동의하거나 반박하지는 않는다.

## 논증을 제시한 글 · [[reading-43]]
BERTology Meets Biology: Interpreting Attention in Protein Language Models

이 연구는 주의 가중치와 모델 동작의 관계를 상관적으로만 분석하며, Jain & Wallace(2019)와 Wiegreffe & Pinter(2019)를 포함해 주의가 모델 예측을 설명한다고 보려는 시도는 하지 않는다고 명시한다.

4쪽 · https://arxiv.org/pdf/2006.15222#page=4

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

이 문헌은 주의 메커니즘이 텍스트 데이터에 대한 인과적 설명을 산출할 수 없다고 주장하고, 주의 가중치만으로 모델 동작의 인과적 설명을 할 수 없다고 본다.

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 독립 검토
source는 주의-모델 관계를 ‘purely associative’로만 다루며, ‘모델 예측을 설명하려고 하지 않는다’고 분명히 밝히고 있어 target의 “주의만으로는 인과적 설명이 불가능하다”는 문제제기를 보고하는 수준으로 읽을 수 있습니다. 따라서 제안된 분류인 reports는 타당합니다.

## 남은 반론
다만 source는 target의 주장을 직접 검증하거나 옹호하지 않고, 단지 기존 연구들(Jain & Wallace, Wiegreffe & Pinter)을 인용하며 자신들의 분석 범위를 제한합니다. 그래서 이 인용이 target의 정확한 논지를 전부 재현한다고 보기는 어렵고, ‘주의 가중치가 예측 설명이 될 수 있는가’라는 더 넓은 질문에 대한 독립적 판단 근거는 아닙니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

본문에서 TARGET과 연결되는 논지는 저자들이 주의를 설명으로 보지 않고, 인과적 연결이나 예측 설명을 시도하지 않는다는 자기 입장을 명시한다. 다만 이는 TARGET를 직접 비판하기보다 자기 분석의 성격을 한정하는 서술이다.

가장 강한 반읽기는 SOURCE가 attention이 구조와 잘 맞는다는 상관 증거만 제시할 뿐, 인과 설명의 가능성이나 불가능성을 평가하지 않는다는 점이다. 따라서 이 결과는 대상 주장의 전제를 건드리지 못하고, 범위도 단백질 구조 분석에 한정된다.
