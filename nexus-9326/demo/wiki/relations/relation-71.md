---
name: relation-71
description: "판단 유보 · 판단 유보 · 색인 #14 → #31"
---

# 판단 유보 · 판단 유보 · 색인 #14 → #31

비교 대상으로 고른 이유 · 직접 인용

좌측은 attention이 설명이 아니라는 비판적 경험결과이고, 우측은 sparsemax라는 새로운 attention 활성화의 제안과 희소성/성능을 말한다. 그러나 우측 발췌에는 attention이 설명이 될 수 있는지에 대한 직접 주장도 없고, 좌측의 특정 전제(가중치=설명)를 명시적으로 반박하지도 않는다. 따라서 두 문단만으로는 같은 테스트 가능한 명제에서 직접적인 지지·반박 관계를 정할 수 없다.

## 논증을 제시한 글 · [[reading-13]]
Attention is not Explanation

표준 attention 가중치는 예측의 의미 있는 설명이 아니라고 보고, 가중치와 중요도/예측의 관계가 일관되지 않으며 대체 attention 분포도 같은 예측을 낼 수 있다고 주장한다.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 비교 대상 · [[reading-29]]
From Softmax to Sparsemax: A Sparse Model of Attention and Multi-Label Classification

sparsemax는 softmax와 유사하지만 더 희소한 attention 분포를 내며, NLI에서 비슷한 성능과 더 선택적인 attention focus를 보인다고 제안한다.

1쪽 · https://arxiv.org/pdf/1602.02068#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌은 모두 attention을 다루지만, 하나는 설명 가능성에 대한 비판이고 다른 하나는 sparse attention 활성함수 제안이라서 같은 질문에 대한 직접 비교가 되지 않는다. 주어진 발췌만으로는 Jain과 Wallace의 직접 반박 대상이나 조건을 바꾼 후속 검증과 이 sparsemax 논문 사이의 구체적 관계를 특정할 수 없다.

두 발췌는 같은 ‘attention’이라는 용어를 쓰지만, 하나는 attention 가중치의 설명력에 대한 비판이고 다른 하나는 sparsemax 활성함수 및 그 야코비안·손실함수 제안입니다. 후자는 전자의 전제(설명 가능성)나 그에 대한 직접 반박을 명시하지 않으며, 전자의 주장과 동일한 질문에 대한 조건부 검증도 제시하지 않습니다. 따라서 제시된 연결은 본문 근거상 성립하지 않습니다.

## 독립 검토
좌측은 표준 attention이 의미 있는 설명이 아니라고 보고, 가중치와 중요도/예측의 불일치 및 대안 분포의 동일 예측 가능성을 제시한다. 우측은 sparsemax가 softmax보다 더 희소한 attention 분포를 내고 NLI에서 비슷한 성능과 더 선택적인 focus를 보인다고 말할 뿐, attention이 설명인지 여부나 좌측의 전제를 직접 겨냥하지 않는다.

## 남은 반론
우측 발췌에는 설명 가능성에 대한 직접 주장이나 반박이 없어, 이 둘만으로는 같은 테스트 가능한 명제에 대한 직접 지지·반박인지 판정할 수 없다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

저자 Jain과 Wallace가 대상 논문의 직접 주장을 인용한다기보다, 주의 가중치가 출력의 설명이라는 전제를 문제 삼는다. 대상은 소프트맥스에서 스파스맥스로의 주의 메커니즘을 다루는 논문이지만, 여기서는 그 논문 자체의 특정 입장을 재진술하지 않는다.

강한 반읽기는 ‘attention’이란 공통 용어만 있고, SOURCE가 겨냥한 설명성 전제와 TARGET의 sparsemax 제안은 다른 주장이라는 점입니다. TARGET의 한계 언급도 GPU 친화성 문제이지 설명가능성 논쟁이 아니므로, SOURCE가 그 전제를 직접 논박하거나 독립 증거를 제공했다고 볼 수 없습니다.
