---
name: relation-145
description: "판단 유보 · 판단 유보 · 색인 #24 → #30"
---

# 판단 유보 · 판단 유보 · 색인 #24 → #30

비교 대상으로 고른 이유 · 공통 개념 · 개연성, 내부표상

두 문서는 모두 주의의 역할을 설명하지만, 하나는 언어모델의 특정 구현에서의 효율·성능 개선을 보고하고 다른 하나는 시각 장면 표상의 인지이론을 제시하므로 동일 질문에 대한 직접적인 비교 대상이 아니며, 전자가 후자의 전제를 지지하거나 반박한다고 말할 근거도 없다.

## 논증을 제시한 글 · [[reading-22]]
Improving language models by retrieving from trillions of tokens

주의 메커니즘의 일부 변형은 성능과 효율을 동시에 개선하지만, 이는 크로스-어텐션의 상대적 인코딩이나 이전 청크 조건화 같은 특정 설계 선택에 한정된다.

30쪽 · https://arxiv.org/pdf/2112.04426#page=30

## 비교 대상 · [[reading-28]]
The Dynamic Representation of Scenes

주의는 필요한 순간에 필요한 대상을 정밀하고 일관되게 표상하게 하여 장면의 안정적 표현을 가능하게 한다고 주장한다.

17쪽 · https://www.cs.ubc.ca/~rensink/publications/download/VisCog_00.02.pdf#page=1

## 독립 검토
두 문서는 같은 질문에 대한 직접 비교로 맞물리지 않습니다. SOURCE는 언어모델 학습에서 ‘relative encodings in cross-attention’, ‘conditioning the encoder on the previous chunk’ 같은 설계가 성능과 효율을 함께 개선한다는 특정 결과를 보고할 뿐, attention 가중치의 설명 가능성이나 장면 표상의 인지이론을 논하지 않습니다. TARGET는 change blindness를 근거로 ‘focused attention’이 한 번에 하나의 객체에 대한 시공간적 일관성을 제공한다고 주장하는 장면 표상 이론을 제시하지만, SOURCE의 결과와 같은 질문축이 아닙니다. 따라서 SOURCE가 TARGET의 전제를 지지하거나 반박한다는 연결은 성립하지 않고, 제시된 관계는 범주가 달라 unresolved가 가장 적절합니다.

## 남은 반론
SOURCE의 개선 결과는 cross-attention와 인코더 조건화라는 구현 세부에 한정되며, attention 가중치 자체가 예측의 ‘설명’이 될 수 있는지에 대한 논증이 아닙니다. TARGET 역시 ‘주의가 장면을 안정적으로 표상한다’는 이론적 주장이지, 가중치 해석 가능성 문제에 대한 직접 명제는 아닙니다. 두 인용 사이에는 동일한 명제, 직접 반박, 또는 조건 변경을 통한 검증이라는 연결 고리가 부족합니다.

[[argument]] · [[escalations]]
