---
name: relation-138
description: "판단 유보 · 판단 유보 · 색인 #27 → #33"
---

# 판단 유보 · 판단 유보 · 색인 #27 → #33

비교 대상으로 고른 이유 · 공통 개념 · 개입, 내부표상, 인과성

두 문서는 모두 attention/head의 역할을 다루지만, 한쪽은 attention을 인과적으로 해석하는 새 방법을 제안하고 다른 쪽은 특정 ICL 과제에서 causal effect와 attention 패턴의 상관적 관찰을 제시할 뿐이어서, 'attention 가중치가 예측의 설명인가'라는 동일 질문에 대한 정밀한 지지·반박 관계로는 정렬되지 않는다. 따라서 범위가 달라 직접적인 대응은 불충분하다.

## 논증을 제시한 글 · [[reading-25]]
Pinpointing Attention-Causal Communication in Language Models

이 문서는 attention 가중치 자체가 아니라, QK 기반의 attention이 인과적 분석과 통신 그래프 구성에 유용하다고 설명하며 이전 관찰을 바탕으로 방법을 확장한다고 말한다.

10쪽 · https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=10

## 비교 대상 · [[reading-31]]
Function Vectors in Large Language Models

이 문서는 몇몇 attention head의 높은 causal effect와 몇몇 ICL 프롬프트에서의 attention 패턴, 그리고 induction heads의 역할을 보고하지만, attention 가중치가 모델 예측의 설명이 될 수 있는지에 대한 일반 주장이나 직접 반박은 제시하지 않는다.

44쪽 · https://arxiv.org/pdf/2310.15213#page=44

## 독립 검토
두 문서는 동일한 정밀 주장에 대한 직접 지지·반박 관계로 정렬되지 않습니다. 왼쪽 문서는 attention-causal communication 문제를 정의하고 QK 행렬의 singular vector, relative attention을 이용해 인과적으로 유용한 근사 방법을 제안하며, 이전 관찰을 ‘바탕으로’ 확장한다고 말합니다. 오른쪽 문서는 few-shot ICL에서 높은 causal effect(AIE)를 보이는 head와 prefix-matching/induction 패턴의 관찰을 보고할 뿐, attention 가중치가 모델 예측의 일반적 설명인지에 대한 규범적 결론이나 직접 반박은 제시하지 않습니다. 따라서 제시된 관계는 구체적 입증이나 반박이 아니라 범위가 다른 두 연구의 느슨한 관련성에 가깝습니다.

## 남은 반론
가장 큰 한계는 왼쪽이 'attention weights가 설명이 될 수 있는가'라는 일반 철학적 쟁점을 직접 다루기보다 QK 기반 인과 통신 분석 방법을 제안한다는 점, 오른쪽이 특정 ICL 조건과 head 집합의 관찰(AIE, prefix-matching, induction heads)에 국한된다는 점입니다. 두 문장 사이에 직접적인 전제 충돌이나 명시적 반박 문구가 없으므로, 'refutes'나 강한 지지로 해석할 근거가 없습니다.

[[argument]] · [[escalations]]
