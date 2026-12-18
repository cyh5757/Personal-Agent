---
name: relation-18
description: "반박 · 판단 유보 · 색인 #33 → #1"
---

# 반박 · 판단 유보 · 색인 #33 → #1

비교 대상으로 고른 이유 · 직접 인용

소스는 특정 논문명을 직접 언급하며 “attention weights alone do not fully explain model outputs”에 근거해 그 작업을 ‘motivation’으로 삼는다고 쓴다. 그러나 대상은 바로 그 전제에 대해, 해당 결론이 설명 정의에 달려 있고 prior work가 attention의 설명 가능성을 ‘disprove’하지 못한다고 명시적으로 반박한다. 동일한 쟁점에 대한 직접 반박이므로 refutes가 가장 적절하다. 다만 대상의 주장은 RNN과 설명 개념에 관한 것으로, 소스의 함의는 후속 맥락에서 attention weights만으로는 충분치 않다는 범위에 한정된다.

## 논증을 제시한 글 · [[reading-31]]
Function Vectors in Large Language Models

주의 가중치만으로는 모델 출력을 충분히 설명하지 못한다는 점을 근거로, 이 논문은 해당 주장에 동의하며 그 비판이 지닌 동기를 서술한다.

9쪽 · https://arxiv.org/pdf/2310.15213#page=9

## 비교 대상 · [[reading-1]]
Attention is not not Explanation

주의(attention)는 설명이 될 수 없다는 강한 결론은 설명의 정의와 모델 전체 요소를 반영하지 않은 채 제시된 것이며, prior work는 attention의 explainability 유용성을 입증/반박하지 못한다는 입장이다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 최초 제안과 이견 · 문헌 소개
소스는 대상 논문의 입장을 직접 비판하거나 검증하는 것이 아니라, 대상 논문이 다루는 문제의식과 설명가능성 논의를 소개하고 있어 관계는 보고에 그친다. 다만 소스의 주장 범위는 attention 가중치 단독으로는 충분한 설명이 아니라는 관찰이며, 대상은 attention이 설명이 될 수 있는지 자체를 검토하는 범위이다.

소스는 대상 논문이 attention 해석 가능성에 관한 논의를 인용하며 ‘attention weights alone do not fully explain model outputs’라는 동기를 제시할 뿐, 대상 논문의 구체적 입장을 직접 보고하거나 그 전제에 대한 반박을 담고 있지 않습니다. 따라서 관계는 reports가 아니라, 단지 같은 문제를 언급하는 수준에 머물러 있습니다.

## 독립 검토
소스는 Jain & Wallace를 인용하며 attention weights만으로는 모델 출력을 완전히 설명하지 못한다는 동기를 밝힐 뿐, 대상 논문의 ‘주의는 설명이 될 수 없다’는 결론에 대한 직접 반박을 하지 않습니다. 오히려 대상은 그 결론이 설명 정의와 모델 전체 요소에 달렸고, prior work가 유용성을 ‘disprove’하지 못했다고 명시해 직접 이의제기합니다.

## 남은 반론
판단의 경계는 두 글이 같은 질문을 다루더라도 소스가 대상의 구체적 주장에 대한 반박인지, 아니면 단순히 관련 문헌을 동기 삼아 자신들의 연구 방향을 설명하는지 구별해야 한다는 점입니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

저자들(Eric Todd 외)은 주석에서 TARGET(위그레프·핀터)의 논의를 인용하며, 주의 가중치만으로는 모델 출력을 충분히 설명하지 못한다는 입장을 연구 동기로 소개한다. 이는 TARGET의 문제제기를 요약한 것이지, 저자들이 그 전제나 방법을 직접 반박하는 내용은 아니다.

최강의 반읽기는 SOURCE가 단지 주의의 해석 범위를 확장하려는 것이지, 주의가 설명이 아니라는 전제를 반박하는 것은 아니다. 따라서 0의 주장과는 주제만 겹치고, 명시적 이의 제기나 반증은 없다.
