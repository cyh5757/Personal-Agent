---
name: relation-207
description: "판단 유보 · 판단 유보 · 색인 #8 → #14"
---

# 판단 유보 · 판단 유보 · 색인 #8 → #14

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 반박, 설명성, 충실성

소스는 attention 가중치의 설명 가능성을 직접 반박하는 Jain과 Wallace의 핵심 주장 자체를 인용하지만, Wiegreffe와 Pinter의 직접 반박이나 후속 연구의 조건부 검증은 포함하지 않는다. 따라서 이 둘 사이의 정확한 관계를 특정하기에 증거가 부족하다.

## 논증을 제시한 글 · [[reading-8]]
A Survey on Vision Transformer

Transformer의 설명 가능성은 여전히 어려운 문제이며, 특히 주의 가중치가 왜 잘 작동하는지 명확히 설명하기는 어렵다고 본다.

16쪽 · https://arxiv.org/pdf/2012.12556#page=16

## 비교 대상 · [[reading-13]]
Attention is not Explanation

주의 가중치는 입력의 상대적 중요도를 전달하는 것으로 종종 제시되지만, 실제로는 예측의 의미 있는 설명이 아니며 표준 attention 모듈은 그렇게 취급되어서는 안 된다고 주장한다.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 독립 검토
좌측 소스는 비전 트랜스포머의 일반적 설명 가능성 문제를 언급하며, 특히 ‘왜 transformer가 잘 작동하는지 명확히 설명하기 어렵다’는 포괄적 진술만 제공합니다. 우측 타깃의 핵심 주장인 ‘attention 가중치는 예측에 대한 의미 있는 설명이 아니며 표준 attention 모듈로 그렇게 취급해서는 안 된다’는 직접적 반박은 좌측에 없으므로, 두 문헌의 관계를 ‘unresolved’로 두는 판단은 타당합니다.

## 남은 반론
좌측은 attention 가중치에 관한 직접 논쟁(Jain & Wallace의 주장 자체, Wiegreffe & Pinter의 반박, 조건부 후속 검증)을 다루지 않고, 대상도 비전 트랜스포머의 설명 난점입니다. 따라서 attention-설명성 논쟁에 대한 정밀한 지지·반박·조건부 검증 관계를 이 소스만으로는 특정할 수 없습니다.

[[argument]] · [[escalations]]
