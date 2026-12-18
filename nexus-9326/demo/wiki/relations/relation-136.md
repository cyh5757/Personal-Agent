---
name: relation-136
description: "판단 유보 · 판단 유보 · 색인 #24 → #3"
---

# 판단 유보 · 판단 유보 · 색인 #24 → #3

비교 대상으로 고른 이유 · 공통 개념 · 내부표상, 충실성, 해석가능성

두 문단 모두 모델 내부 메커니즘이 예측 능력에 영향을 준다는 점은 다루지만, 하나는 retrieval/attention 설계의 개선 효과이고 다른 하나는 LSTM의 장기 의존성 학습 능력으로, 질문의 ‘attention 가중치가 설명이 될 수 있는가’와 직접 대응하는 동일한 주장이나 직접 반박 관계로 정렬하기에 근거가 부족하다.

## 논증을 제시한 글 · [[reading-22]]
Improving language models by retrieving from trillions of tokens

이 문단은 상대적으로 긴 구간을 가중치나 인코딩을 조정해 더 잘 처리하도록 설계 요소를 바꾸면 성능과 효율이 달라질 수 있음을 말한다.

30쪽 · https://arxiv.org/pdf/2112.04426#page=30

## 비교 대상 · [[reading-3]]
Long Short-Term Memory

이 문단은 LSTM이 장기 시간 지연 문제를 해결하도록 고안된 새 순환 구조이며, 1000스텝을 넘는 간격도 학습할 수 있다고 주장한다.

1735쪽 · https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=1

## 독립 검토
두 문단은 모두 모델 구조를 바꿔 성능/학습 가능 구간에 영향을 준다는 점을 말하지만, 제시된 대응은 ‘attention 가중치가 설명인가’라는 쟁점과 직접 맞물리지 않습니다. SOURCE는 상대적 인코딩, 이전 청크 조건부 인코딩, 임베딩 공유 여부가 학습 단계 수·계산 효율·성능에 주는 개선을 보고할 뿐이며, TARGET는 LSTM이 장기 시간 지연을 다루도록 설계되어 1000스텝 이상도 학습할 수 있다고 설명합니다. 따라서 본문들 사이에는 동일한 명제의 검증이나 직접 반박이 아니라, 서로 다른 아키텍처와 다른 질문에 대한 서술만 있습니다.

## 남은 반론
가장 큰 한계는 SOURCE가 attention 가중치의 설명력이나 그에 대한 직접 반박을 전혀 다루지 않는다는 점입니다. 또한 TARGET도 attention 해석 논쟁이 아니라 LSTM의 장기 의존성 학습 능력을 소개하는 내용이라, 둘을 같은 축에서 비교할 근거가 부족합니다.

[[argument]] · [[escalations]]
