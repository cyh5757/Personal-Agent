---
name: reading-2
description: "Show, Attend and Tell: Neural Image Caption Generation with Visual Attention"
---

# Show, Attend and Tell: Neural Image Caption Generation with Visual Attention

Kelvin Xu, Jimmy Lei Ba, Ryan Kiros, Kyunghyun Cho, Aaron C. Courville, Ruslan Salakhutdinov, Rich Zemel, Yoshua Bengio (2015) · https://arxiv.org/abs/1502.03044

arXiv v3 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-10]] 해석가능성 · [[concept-12]] 어텐션 시각화

## 방법
이미지의 합성곱 특징맵에서 위치별 annotation vector를 만들고, LSTM 디코더가 이전 단어와 hidden state에 조건화된 attention으로 각 시점의 context vector를 계산해 캡션을 생성한다. soft attention은 표준 역전파로 학습하고, hard attention은 변분 하한과 REINFORCE 추정으로 학습한다.

## 논지
attention 기반 캡션 모델이 Flickr8k, Flickr30k, MS COCO에서 상태 최고 수준의 성능을 내며, attention 시각화를 통해 생성 중 어떤 이미지 부분을 보고 있는지 해석할 수 있다고 주장한다. 또한 soft/hard 두 attention 변형을 하나의 틀에서 제시한다.

## 근거 · 2쪽
두 가지 attention 기반 이미지 캡션 생성기를 공통 틀로 제안하며, soft attention은 표준 backprop으로, hard attention은 근사 변분 하한 또는 REINFORCE로 학습한다고 밝힌다.

https://arxiv.org/pdf/1502.03044#page=2

## 근거 · 8쪽
attention을 시각화하면 모델이 학습한 정렬을 볼 수 있고, 이 접근은 객체 검출에만 의존하는 기존 해석보다 더 유연하며 비객체 영역에도 주의를 둘 수 있다고 말한다.

https://arxiv.org/pdf/1502.03044#page=8

## 서지와 논증 관계
[[work-w1514535095]]

- [[relation-1]] · 판단 유보 · 문헌 소개 ← [[work-w2968210605]]
- [[relation-20]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]
- [[relation-21]] · 검토 동의 · 보완 ← [[work-w2118463056]]
- [[relation-22]] · 검토 동의 · 확장 → [[work-w2133564696]]
- [[relation-23]] · 판단 유보 · 지지 ← [[work-w3187418919]]
- [[relation-24]] · 검토 동의 · 보완 ← [[work-w3022265721]]
- [[relation-25]] · 판단 유보 · 문헌 소개 ← [[work-w2934842096]]
- [[relation-26]] · 판단 유보 · 지지 ← [[work-w4285175926]]
- [[relation-27]] · 판단 유보 · 판단 유보 ← [[work-w3125508822]]
- [[relation-28]] · 판단 유보 · 지지 ← [[work-w7152006522]]
- [[relation-29]] · 판단 유보 · 판단 유보 ← [[work-w1902237438]]
- [[relation-30]] · 판단 유보 · 판단 유보 → [[work-w2122710056]]
- [[relation-31]] · 판단 유보 · 판단 유보 ← [[work-w2253795368]]
- [[relation-123]] · 검토 동의 · 지지 → [[work-w1544827683]]
- [[relation-190]] · 판단 유보 · 판단 유보 ← [[work-w3037620288]]
- [[relation-191]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]

## 한계
어텐션 시각화는 모델이 어디에 주의를 두는지 보여 주지만, 논문 자체는 이를 예측의 인과적 설명으로 검증하지는 않는다. 또한 저자들도 BLEU와 검증셋 로그우도 사이의 상관이 후반 학습에서 깨질 수 있음을 언급한다.

[[argument]]
