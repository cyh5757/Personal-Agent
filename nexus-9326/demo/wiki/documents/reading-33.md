---
name: reading-33
description: "Round and Round We Go! What makes Rotary Positional Encodings useful?"
---

# Round and Round We Go! What makes Rotary Positional Encodings useful?

Federico Barbero, Alex Vitvitskyi, Christos Perivolaropoulos, Razvan Pascanu, Petar Veličković (2025) · https://arxiv.org/abs/2410.06205

arXiv v3 · [[category-1]] 모델 해석가능성 · [[concept-10]] 해석가능성 · [[concept-7]] 반박 · [[concept-4]] 개연성

## 방법
사전학습된 Gemma 7B와 Llama3.1 8B의 RoPE 쿼리·키 내부를 분석하고, 주파수별 2-노름 분포를 측정하며, 단일 주파수에 대한 수학적 구성과 정리로 positional/semantic attention의 가능성과 한계를 보였다. 또한 Gemma 2B를 다시 학습해 낮은 주파수를 제거한 p-RoPE를 퍼플렉서티로 검증했다.

## 논지
RoPE의 핵심 유용성은 거리 증가에 따른 단순 감쇠가 아니라, 높은 주파수로는 위치 기반 attention head를, 낮은 주파수로는 의미 채널을 구성하게 해 주는 데 있다. 따라서 자주 인용되는 ‘거리와 함께 attention이 줄어든다’는 설명은 일반적 핵심 이유가 아니며, 저주파 제거는 일부 설정에서 성능을 유지하거나 개선한다.

## 근거 · 4쪽
저자는 RoPE가 보스 토큰을 향한 낮은 주파수 의미 채널과 높은 주파수의 위치적 attention을 함께 사용한다고 해석하며, 이 채널은 제한된 8k 문맥에서는 안정적이지만 긴 문맥에서는 깨질 수 있다고 본다.

https://arxiv.org/pdf/2410.06205#page=4

## 근거 · 10쪽
저자는 Gemma 2B를 새로 학습해 RoPE의 가장 낮은 주파수를 잘라낸 p-RoPE를 비교했고, 이를 통해 낮은 주파수 제거가 성능을 유지하거나 개선할 수 있다고 보고했다.

https://arxiv.org/pdf/2410.06205#page=10

## 서지와 논증 관계
[[work-w4403344704]]

- [[relation-85]] · 판단 유보 · 문헌 소개 → [[work-w4285175926]]
- [[relation-154]] · 판단 유보 · 판단 유보 → [[work-w3021385998]]
- [[relation-155]] · 판단 유보 · 판단 유보 → [[work-w4226082499]]
- [[relation-156]] · 판단 유보 · 판단 유보 → [[work-w3030406438]]

## 한계
저자들도 메커니즘 해석이 RoPE 사용의 전 범위를 다 설명하지는 못한다고 밝히며, 중간 대역의 역할은 0이 아니어서 여전히 가능성이 남아 있다. 또한 p-RoPE의 효과는 2B 규모와 8k 문맥의 퍼플렉서티로만 확인했을 뿐, 더 큰 문맥에서의 일반화나 downstream 성능은 충분히 검증하지 못했다.

[[argument]]
