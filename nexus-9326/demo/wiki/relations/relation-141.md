---
name: relation-141
description: "판단 유보 · 판단 유보 · 색인 #36 → #28"
---

# 판단 유보 · 판단 유보 · 색인 #36 → #28

비교 대상으로 고른 이유 · 공통 개념 · 개입, 반박, 인과성

오른쪽은 attention 가중치가 설명이 아니라는 일반적 주장과 그 이유를 제시하지만, 왼쪽은 특정 실험에서 attention 분포를 중요도 지표로 직접 쓰는 데 한계가 있다고 말할 뿐, 오른쪽의 핵심 전제인 'attention layers에서 인과 설명은 불가능하다'를 직접 반박하거나 승인하지 않는다. 다만 왼쪽의 언급은 attention 해석의 신뢰성이 조건부로 약화될 수 있음을 보여 주어 같은 질문에 대한 보완적 맥락을 제공하지만, 같은 좁은 명제에 대한 독립적 지지나 직접 반박으로는 부족하다.

## 논증을 제시한 글 · [[reading-34]]
Sudden Drops in the Loss: Syntax Acquisition, Phase Transitions, and Simplicity Bias in MLMs

Attention 분포만으로는 중요도 척도로 직접 적용할 수 없어서, SAS 관련 증거는 약화되며 해석에 한계가 있다.

26쪽 · https://arxiv.org/pdf/2309.07311#page=26

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

attention layers의 가중치만으로는 모델 행위에 대한 인과적 설명을 줄 수 없고, attention 기반 인과 설명은 실패한다고 본다.

1786쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=7

## 최초 제안과 이견 · 관점 차이
왼쪽은 예측 성능의 단계적 전이를 연속형 측정으로 재검증한 결과이고, 오른쪽은 주의 가중치가 설명이 아니라는 일반적 논지를 제시하므로 같은 ‘attention이 설명이 될 수 있는가’ 질문에 대한 서로 다른 초점의 주장이다. 다만 왼쪽은 설명 가능성 자체를 직접 다루지 않으므로 직접 반박이나 지지는 아니며, 조건을 바꾼 후속 검증의 범위에 해당한다.

제시된 왼쪽 문단은 SAS와 BLiMP의 성능 단계적 변화가 연속형 대안 지표를 써도 유지된다고 보고할 뿐이며, 오른쪽의 ‘주의 가중치만으로 인과적 설명을 할 수 없다’는 명시적 주장과는 같은 질문을 다루더라도 직접적인 반박/지지 관계를 형성하지 않습니다. 따라서 둘 사이의 관계는 ‘주의 설명 가능성’이라는 넓은 주제 아래의 병렬적 관찰에 가깝고, 제안된 ‘contrasts’도 근거가 약합니다.

## 독립 검토
왼쪽은 attention 분포가 중요도 지표로 직접 쓰이기 어렵다는 점을 제한적으로 인정하지만, 오른쪽은 attention weights만으로 인과 설명이 불가능하다고 명시적으로 주장한다. 그러나 왼쪽에는 오른쪽의 특정 명제에 대한 직접 반박이나 승인, 혹은 같은 범위의 검증이 없어서 두 문헌을 같은 좁은 주장에 대해 연결할 근거가 부족하다.

## 남은 반론
왼쪽의 근거는 SAS 사례의 해석 한계에 국한되며, attention layers 전반의 인과 설명 불가능성이라는 일반 명제로는 확장되지 않는다.

[[argument]] · [[escalations]]
