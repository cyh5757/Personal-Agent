---
name: relation-81
description: "판단 유보 · 판단 유보 · 색인 #15 → #31"
---

# 판단 유보 · 판단 유보 · 색인 #15 → #31

비교 대상으로 고른 이유 · 직접 인용

본문은 표적 논문 자체의 입장을 직접 언급하지 않고, 주어진 저자들이 주의(attention) 가중치를 설명 가능성 논의에 일반적으로 연결한다고 서술한다. 표적에 대한 명시적 주장, 비판, 또는 독립적 실험 결과는 보이지 않는다.

## 논증을 제시한 글 · [[reading-14]]
Is Attention Explanation? An Introduction to the Debate

본문은 표적 논문 자체의 입장을 직접 언급하지 않고, 주어진 저자들이 주의(attention) 가중치를 설명 가능성 논의에 일반적으로 연결한다고 서술한다. 표적에 대한 명시적 주장, 비판, 또는 독립적 실험 결과는 보이지 않는다.

3889쪽 · https://aclanthology.org/2022.acl-long.269.pdf#page=1

## 비교 대상 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

sparsemax는 backpropagation으로 학습 가능한 sparse attention 활성화다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 최초 제안과 이견 · 지지
이 논문은 주의 가중치가 입력과 네트워크의 나머지를 잇는 연결이며 역전파로 학습된다고 말하고, 대상 논문은 sparsemax의 야코비안을 계산해 역전파 학습 네트워크에서 쓸 수 있다고 말한다.

소스는 attention weights가 네트워크와 입력을 연결해 설명에 쓰인다고 하며, 대상은 그런 가중치를 역전파 네트워크에서 사용할 수 있게 하는 구체적 방법을 제시한다.

## 독립 검토
SOURCE는 attention weights를 설명가능성에 활용할 수 있다는 일반적 문제의식을 말할 뿐, TARGET 0의 sparsemax가 backpropagation으로 학습 가능하다는 기술적 주장이나 TARGET 1의 GPU 비친화성/구현 제약을 직접 다루지 않습니다. 가장 가까운 연결은 ‘가중치 해석 가능성’ 일반론이지만, 대상 명제가 다른 알고리즘 속성입니다.

## 남은 반론
강한 역해석은 SOURCE가 attention 해석 논쟁의 배경만 제시하고, 특정 활성화 함수의 미분 가능성이나 GPU 구현 제약을 말하지 않는다는 점입니다. 따라서 동일 주장의 직접 대상이 아니며, 대상 명제에 대한 반박이나 독립 증거로 보기 어렵습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

본문은 표적 논문 자체의 입장을 직접 언급하지 않고, 주어진 저자들이 주의(attention) 가중치를 설명 가능성 논의에 일반적으로 연결한다고 서술한다. 표적에 대한 명시적 주장, 비판, 또는 독립적 실험 결과는 보이지 않는다.

강한 역해석은 SOURCE가 attention 해석 논쟁의 배경만 제시하고, 특정 활성화 함수의 미분 가능성이나 GPU 구현 제약을 말하지 않는다는 점입니다. 따라서 동일 주장의 직접 대상이 아니며, 대상 명제에 대한 반박이나 독립 증거로 보기 어렵습니다.
