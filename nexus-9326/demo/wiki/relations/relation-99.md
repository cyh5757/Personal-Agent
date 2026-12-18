---
name: relation-99
description: "판단 유보 · 판단 유보 · 색인 #25 → #31"
---

# 판단 유보 · 판단 유보 · 색인 #25 → #31

비교 대상으로 고른 이유 · 직접 인용

두 발췌는 모두 attention 분포의 형태를 다루지만, 하나는 faithfulness/plausibility 문제와 LSTM의 high conicity를 논하고 다른 하나는 sparsemax의 sparse attention focus를 제안한다. 그러나 Jain과 Wallace, Wiegreffe와 Pinter에 대한 직접 인용된 입장, 그 전제에 대한 직접 반박, 조건을 바꾼 후속 검증은 이 자료에 없다. 따라서 한 테스트 가능한 전제 수준에서 정확히 정렬할 수 없어 관계는 불충분하다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

제시된 발췌에는 특정 논문의 주장, 반박, 후속 검증이 직접적으로 담겨 있지 않고, attention이 더 희소해질 수 있거나 더 compact할 수 있다는 일반적 설명만 있다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 비교 대상 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

제시된 발췌에는 sparsemax가 더 선택적이고 compact한 attention focus를 제공할 수 있다는 일반적 주장만 있다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌은 모두 attention 관련 방법을 다루지만, 하나는 설명 가능성의 한계와 조건을 논하고 다른 하나는 sparse attention 활성화 함수를 제안하는 서로 다른 질문을 다루므로, 전자가 후자의 설명 주장에 대해 직접 지지·반박·수정하는 관계로는 정렬되지 않는다.

제시된 두 문헌은 직접적인 주장-반박 관계로 정렬되지 않습니다. 왼쪽 문헌은 LSTM 기반 인코더의 attention 분포가 ‘충실한 설명도, 그럴듯한 설명도 될 수 없다’고 주장하며 고동성(conicity)과 무작위 순열에서도 의미가 약하다는 관찰을 제시합니다. 오른쪽 문헌은 softmax를 대체하는 sparsemax 활성함수, 효율적 Jacobian 계산, 매끄럽고 볼록한 손실을 제안하는 방법론 논문으로, attention 설명 가능성에 대한 직접 반박이나 조건 수정 검증을 담고 있지 않습니다.

## 독립 검토
두 발췌는 각각 attention 설명의 한계와 sparse attention의 compact성만 제시해, 질문이 요구한 Jain과 Wallace 및 Wiegreffe와 Pinter의 직접 주장·직접 반박·후속 조건변경 검증을 담지 않습니다.

## 남은 반론
경계는 매우 좁습니다: sparsemax의 selective, more compact한 attention focus가 attention weight의 설명 가능성 일반을 지지한다는 결론은 이 두 발췌만으로는 정당화되지 않습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

주어진 발췌는 TARGET 논문의 입장을 직접 설명하거나 반박하는 문맥이 아니라, 현재 저자들이 관련연구를 정리하며 자기 작업의 위치를 설명하는 부분이다. TARGET에 대한 구체적 주장, 방법, 결과가 이 문장들에 나타나지 않는다.

가장 강한 역해석은 SOURCE의 ‘설명성 검증 부족’이 희소한 attention의 일반적 한계를 겨냥한 것이라는 점이지만, TARGET 0의 sparsemax 제안 자체나 TARGET 1의 계산상 장단점 주장까지 직접 반박하는 내용은 아니다. SOURCE는 별도의 근거를 제시하지도 않고, 대상 주장과의 범위가 다르다.
