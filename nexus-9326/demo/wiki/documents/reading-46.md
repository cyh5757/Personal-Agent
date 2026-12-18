---
name: reading-46
description: "Confronting Abusive Language Online: A Survey from the Ethical and Human Rights Perspective"
---

# Confronting Abusive Language Online: A Survey from the Ethical and Human Rights Perspective

Svetlana Kiritchenko, Isar Nejadgholi, Kathleen Fraser (2021) · https://arxiv.org/abs/2012.12305

arXiv v2 · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-7]] 반박 · [[concept-2]] 설명성 · [[concept-8]] 조건부 검증

## 방법
온라인 유해언어 탐지에 관한 문헌을 윤리·인권 관점에서 체계적으로 검토하고, 특히 설명가능성 절에서 attention 메커니즘을 설명 근거로 쓰는 기존 연구와 그 비판을 정리한다. 직접 실험을 수행한 논문이 아니라, 기존 연구들의 주장·반박·한계를 종합한 서베이다.

## 논지
이 글은 attention 가중치가 항상 설명이 되는 것은 아니며, 모델 설명으로 쓰이려면 추가 조건과 검증이 필요하다고 본다. 특히 black box 모델의 설명가능성을 다루면서, attention이 부분적으로는 유용한 단서가 될 수 있어도 그것만으로 결정의 인과적 이유를 보장하지는 못한다고 정리한다.

## 근거 · 19쪽
기존 feature 기반 시스템은 어느 정도 해석 가능하지만 정확도가 낮고, deep learning은 black box라서 설명을 위해 LIME이나 attention 같은 방법이 시도되었다고 정리한다.

https://arxiv.org/pdf/2012.12305#page=19

## 근거 · 19쪽
attention 메커니즘이 텍스트의 어느 부분이 유해한지 찾는 데 쓰였지만, 그런 메커니즘이 모델 결정에 대한 의미 있는 설명을 제공하는지는 분명하지 않다고 명시한다.

https://arxiv.org/pdf/2012.12305#page=19

## 근거 · 29쪽
설명가능성은 이해관계자별 목적에 맞게 달라져야 하며, 현재 언어기술은 예측 이유를 자연어로 안정적으로 생성하지 못하므로 가장 실현 가능한 설명은 신뢰도 점수라고 정리한다.

https://arxiv.org/pdf/2012.12305#page=29

## 근거 · 30쪽
현재의 언어기술은 예측 이유를 신뢰성 있게 자연어로 만들지 못하고, 가장 achievable한 설명은 모델의 신뢰도 점수라는 점을 분명히 한다.

https://arxiv.org/pdf/2012.12305#page=30

## 근거 · 48쪽
참고문헌 목록에 Dixon et al. 2018, Zhang et al. 2018, Zhou et al. 2021 등의 관련 연구가 나열되어 있으나, 이 블록 자체는 연구 결과나 논지를 서술하지 않는다.

https://arxiv.org/pdf/2012.12305#page=48

## 근거 · 48쪽
참고문헌 목록에 Ziems et al. 2020과 Zufall et al. 2020 등이 포함되지만, 저자의 방법·주장·한계는 제시되지 않는다.

https://arxiv.org/pdf/2012.12305#page=48

## 서지와 논증 관계
[[work-w3115320986]]

- [[relation-108]] · 판단 유보 · 반박 → [[work-w3030406438]]
- [[relation-117]] · 판단 유보 · 문헌 소개 → [[work-w2968210605]]
- [[relation-151]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-159]] · 판단 유보 · 판단 유보 ← [[work-w4308504405]]
- [[relation-170]] · 판단 유보 · 판단 유보 → [[work-w1983870751]]
- [[relation-184]] · 판단 유보 · 판단 유보 → [[work-w3006881356]]
- [[relation-189]] · 검토 동의 · 관점 차이 → [[work-w2977162702]]
- [[relation-203]] · 판단 유보 · 판단 유보 ← [[work-w4312158082]]
- [[relation-209]] · 판단 유보 · 문헌 소개 → [[work-w2934842096]]
- [[relation-211]] · 판단 유보 · 판단 유보 ← [[work-w4285175926]]

## 한계
실질적 논의가 없고 참고문헌만 있어, Jain과 Wallace나 Wiegreffe와 Pinter의 주장에 대한 이 블록 내부 근거를 확인할 수 없다.

[[argument]]
