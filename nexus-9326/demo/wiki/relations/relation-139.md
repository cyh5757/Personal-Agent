---
name: relation-139
description: "판단 유보 · 판단 유보 · 색인 #27 → #28"
---

# 판단 유보 · 판단 유보 · 색인 #27 → #28

비교 대상으로 고른 이유 · 공통 개념 · 개입, 인과성

두 문헌은 같은 핵심 질문(Attention이 설명인가) 을 다루지만, 왼쪽은 attention 내부에 causal communication signal이 존재하며 이를 찾아 설명으로 활용할 수 있다는 새로운 방법을 제시하고, 오른쪽은 attention weight만으로는 causal explanation이 될 수 없다고 단정한다. 그러나 왼쪽은 right의 특정 전제나 추론(예: attention weight 자체가 설명이 될 수 없다는 명제)에 직접 반박하지 않고, 오히려 주어진 조건에서 제한된 heuristic 방법을 제안한다. 오른쪽도 attention weights alone를 문제 삼지만, 왼쪽의 attention-causal communication이라는 더 좁은 개념을 직접 검토하지 않는다. 따라서 직접적인 refutes나 supports로 맞추기에는 범위가 다르고, 가장 보수적으로는 unresolved이다.

## 논증을 제시한 글 · [[reading-25]]
Pinpointing Attention-Causal Communication in Language Models

Attention은 예측에 대한 인과적 설명을 줄 수 있는 대상이며, 저자는 attention-causal communication을 찾아 한 번의 forward pass로 prompt-specific circuit discovery를 할 수 있다고 본다. 다만 이 방법은 heuristic이고, attention weight가 작으면 recursion을 멈추는 등 적용 범위가 제한된다.

1쪽 · https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=1

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

Attention weights alone cannot be used as causal explanations for model behavior, and without surgical intervention on attention systems attention is not explanation.

1786쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=7

## 최초 제안과 이견 · 문헌 소개
출처는 attention을 인과 분석의 대상으로 삼는 방법론을 제안하고, 대상은 attention만으로는 인과적 설명이 불가능하다고 주장하므로 같은 질문에 대한 직접적 입장 차이를 보고하는 관계이다; 다만 출처는 'attention이 설명이 될 수 없다'는 전제를 명시적으로 반박하지는 않는다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 두 인용문은 같은 주제를 다루지만, 제시된 대응은 ‘reports’로도 성립하지 않습니다. 2025 쪽은 attention을 모델 내부의 인과적 소통을 식별하기 위한 분석 대상으로 삼는 방법을 제안하고 있을 뿐, 2020 쪽의 ‘attention weights alone cannot be used as causal explanations’라는 입장을 직접 보고하거나 그 핵심 전제를 특정해 서술하지 않습니다. 반대로 2020 쪽은 주어진 변수들을 모두 통제·조작할 수 없으면 설명이 성립하지 않는다는 더 넓은 주장 속에서 attention만으로는 인과적 설명이 불가하다고 말합니다.

## 독립 검토
두 문헌은 모두 attention의 인과적 설명 가능성을 다루지만, 왼쪽은 attention-causal communication을 찾아 설명에 활용하는 방법 제안이고 오른쪽은 surgical intervention 없이는 attention weights alone가 causal explanation이 될 수 없다고 주장한다. 그러나 왼쪽은 오른쪽의 특정 전제에 대한 직접 반박을 제시하지 않으며, 오른쪽도 왼쪽의 좁은 개념을 직접 검토하지 않아 같은 테스트 가능한 명제로 정렬되지 않는다.

## 남은 반론
인과적 설명의 범위를 attention weights 전체로 둘지, 아니면 attention-causal communication 같은 더 좁은 신호 수준으로 제한할지에 따라 결론이 달라지므로, 이 간격을 메우는 직접 비교 근거가 없다.

[[argument]] · [[escalations]]
