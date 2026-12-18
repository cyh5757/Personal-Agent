---
name: relation-176
description: "판단 유보 · 판단 유보 · 색인 #27 → #47"
---

# 판단 유보 · 판단 유보 · 색인 #27 → #47

비교 대상으로 고른 이유 · 공통 개념 · 개입, 내부표상, 인과성

두 문헌은 모두 모델 내부 표현을 조작해 해석하려는 맥락을 공유하지만, 하나는 attention의 인과적 의미를 분석하는 주장이고 다른 하나는 concept erasure의 목적과 성질을 설명하는 주장이라 같은 정확한 질문에 대한 직접적인 지지·반박·수정 관계로 맞물리지는 않는다. 따라서 범위가 달라 정밀한 대응이 부족하므로 가장 보수적으로 불명확으로 남긴다.

## 논증을 제시한 글 · [[reading-25]]
Pinpointing Attention-Causal Communication in Language Models

모델 해석에서 의미 있는 설명은 인과적 관계를 포착해야 한다는 문제의식 아래, 주의(attention)를 핵심 계산으로 보고 이를 인과적으로 분석하려는 접근을 제시한다.

10쪽 · https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=10

## 비교 대상 · [[reading-42]]
LEACE: Perfect linear concept erasure in closed form

개념 삭제(concept erasure)는 해석 가능성을 높이기 위해 임베딩에서 특정 개념을 제거하여 모델 행동 변화를 관찰하는 데 쓰일 수 있다고 설명한다.

1쪽 · https://arxiv.org/pdf/2306.03819#page=1

## 독립 검토
두 문헌은 모두 모델 내부 표현을 다룬다는 점만 공유할 뿐, 하나는 attention-causal communication 문제를 정의하고 주의의 인과적 유용성을 찾는 방법을 제안하며, 다른 하나는 concept erasure의 목적과 LEACE의 성질을 설명합니다. 따라서 제시된 source_claim과 target_claim 사이에는 같은 정확한 질문에 대한 직접적 지지·반박·조건부 검증 관계가 드러나지 않습니다.

## 남은 반론
가장 큰 한계는 target 문헌이 특정 개념 삭제 기법의 일반적 목적을 소개할 뿐, attention 가중치의 설명 가능성이나 Jain/Wallace의 전제, Wiegreffe/Pinter의 직접 반박을 다루지 않는다는 점입니다. 또한 source 문헌은 attention의 인과적 분석을 제안하지만 concept erasure와의 비교·수정 관계를 명시하지 않아 정밀한 대응을 만들 근거가 부족합니다.

[[argument]] · [[escalations]]
