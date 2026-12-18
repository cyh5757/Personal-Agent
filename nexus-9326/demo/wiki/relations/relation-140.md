---
name: relation-140
description: "관점 차이 · 판단 유보 · 색인 #33 → #28"
---

# 관점 차이 · 판단 유보 · 색인 #33 → #28

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 개입, 인과성

두 글은 attention의 설명 가능성을 같은 주제로 다루지만, 한쪽은 causal mediation으로 특정 attention head가 task 정보를 전달하는 내부 메커니즘을 제시하고 다른 쪽은 attention weights alone을 causal explanation으로 쓸 수 없다고 주장한다. 그러나 후자는 주어진 인용에서 attention 메커니즘 전반의 해석 가능성을 일반적으로 비판할 뿐, 전자가 말하는 function vector나 causal mediation 결과를 직접 겨냥해 반박하지는 않는다. 따라서 직접 반박(refutes)보다 같은 질문에 대한 상반된 입장의 대비(contrasts)가 가장 적절하다.

## 논증을 제시한 글 · [[reading-31]]
Function Vectors in Large Language Models

최근 연구는 일부 attention head가 ICL에서 task 정보를 전달하는 causal mechanism을 이루며, 이 기여를 통해 function vector를 추출할 수 있다고 본다.

2쪽 · https://arxiv.org/pdf/2310.15213#page=2

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

attention weights만으로는 모델 행동의 causal explanation을 줄 수 없고, attention layers over text data에서 causal explanations는 불가능하다고 본다.

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 최초 제안과 이견 · 문헌 소개
비교 대상은 대상 논문의 주장을 단순히 소개하는 수준이고, 소스 논문은 직접 반박이 아니라 기능 벡터와 인과적 attention head의 역할을 분석하는 별도 결과를 제시할 뿐이므로, 명시적 반박·지지·수정 관계를 둘 근거가 없다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 두 발췌문은 모두 주의 메커니즘과 설명 가능성을 다루지만, 왼쪽은 주의 헤드와 함수 벡터의 인과적 메커니즘을 분석하는 2024년 후속 연구이고, 오른쪽은 주의층에서 인과적 설명이 불가능하다고 주장하는 2020년 논문의 입장을 소개합니다. 그러나 왼쪽 발췌문에는 오른쪽 논문이나 그 전제에 대한 직접 반박, 지지, 혹은 조건부 수정이 명시되어 있지 않아 관계를 보고(reports)로만 둘 수 있습니다.

## 독립 검토
두 글은 모두 attention의 설명 가능성을 다루지만, 한쪽은 ICL에서 일부 attention head가 function vector를 전달한다는 causal mediation 결과이고, 다른 쪽은 attention layers로부터 causal explanation이 불가능하다고 일반 주장할 뿐이어서 같은 테스트 가능한 명제에 대한 직접 충돌로는 정렬되지 않습니다.

## 남은 반론
경계는 ‘attention weights가 예측 설명이 될 수 있는가’라는 일반 질문이지만, 제공된 인용만으로는 attention weights 자체와 function vector/causal mediation 결과를 같은 수준에서 비교할 수 없어, 후속 연구가 Jain과 Wallace 또는 Wiegreffe와 Pinter의 특정 전제를 직접 반박했다고 말하기 어렵습니다.

[[argument]] · [[escalations]]
