---
name: reading-17
description: "GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding"
---

# GShard: Scaling Giant Models with Conditional Computation and Automatic Sharding

Dmitry Lepikhin, HyoukJoong Lee, Yuanzhong Xu, Dehao Chen, Orhan Fırat, Yanping Huang, Maxim Krikun, Noam Shazeer, Zhifeng Chen (2020) · https://arxiv.org/abs/2006.16668

arXiv v1 · [[category-4]] 효율성과 확장성 · [[concept-3]] 트랜스포머 · [[concept-13]] 조건부 계산 · [[concept-5]] 병렬화 · [[concept-10]] 스케일링

## 방법
GShard는 소수의 텐서에 sharding 주석을 붙이고 XLA SPMD 분할기를 통해 자동 분할·재배치하는 방식이며, Transformer의 일부 FFN을 top-2 gating MoE로 바꿔 전문가를 분산 배치해 학습한다. 또한 라우팅과 통신을 einsum, all-to-all, all-reduce로 표현해 2048 TPU에서 대규모 병렬 실행을 가능하게 했다(블록 16, 55, 60-61).

## 논지
조건부 계산과 자동 샤딩을 결합하면 Transformer 기반 대규모 번역 모델이 계산 비용과 컴파일 시간을 서브선형으로 유지하면서도 성능을 크게 올릴 수 있으며, 600B 규모의 MoE 모델이 100개 언어→영어 번역에서 더 나은 품질을 보였다(블록 2-3, 13-14, 115-116).

## 근거 · 1쪽
GShard는 최소한의 주석 API와 XLA 확장으로 모델 코드를 크게 바꾸지 않고 다양한 병렬 패턴을 표현하며, 600B+ 파라미터의 다국어 Transformer MoE를 자동 샤딩으로 학습해 2048 TPU v3에서 4일 만에 번역 품질을 크게 높였다고 말한다.

https://arxiv.org/pdf/2006.16668#page=1

## 근거 · 10쪽
SPMD 분할기는 주석이 붙은 그래프를 모든 장치에서 실행되는 단일 프로그램으로 바꾸어, 장치 수와 무관하게 거의 일정한 컴파일 시간을 제공한다고 설명한다.

https://arxiv.org/pdf/2006.16668#page=10

## 근거 · 25쪽
GShard를 사용해 sparse MoE Transformer를 확장했고, 100개 언어→영어 번역에서 600B 파라미터 모델을 4일에 학습하며 이전 기법보다 더 좋은 품질과 효율을 보였다고 결론짓는다.

https://arxiv.org/pdf/2006.16668#page=25

## 근거 · 25쪽
저자는 파라미터 수가 곧 유효 용량을 뜻하지는 않으며, 대규모 다중태스크에서 데이터 불균형과 용량 병목/positive transfer를 함께 고려해야 한다고 적는다.

https://arxiv.org/pdf/2006.16668#page=25

## 서지와 논증 관계
[[work-w3040573126]]

- [[relation-28]] · 판단 유보 · 보완 → [[work-w2130942839]]
- [[relation-32]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-37]] · 판단 유보 · 판단 유보 ← [[work-w3171649327]]
- [[relation-39]] · 판단 유보 · 지지 → [[work-w2963542740]]
- [[relation-53]] · 판단 유보 · 지지 → [[work-w2898627924]]
- [[relation-54]] · 판단 유보 · 판단 유보 → [[work-w3066373881]]

## 한계
문헌 비교는 주로 기존 파이프라인 병렬, Mesh TensorFlow, Zero 등과의 개념적 대비에 머물며, 특정 문제에서는 모델 규모 확대가 항상 같은 성능 이득을 주지 않는다고 스스로 언급한다. 또 조건부 계산은 번역 품질·효율의 균형을 낫게 했지만, 반복적으로 언급되는 제약은 디바이스 메모리와 정적 형태 제약, 그리고 대규모 파티션에서의 컴파일 복잡도이다(［136］［192］［153］［196］).

[[argument]]
