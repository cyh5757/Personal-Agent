---
name: relation-156
description: "판단 유보 · 판단 유보 · 색인 #35 → #28"
---

# 판단 유보 · 판단 유보 · 색인 #35 → #28

비교 대상으로 고른 이유 · 공통 개념 · 반박

두 글 모두 attention/encoding이 설명에 쓰일 수 있는지 다루지만, 하나는 RoPE의 특정 성질과 후속 수정의 정당화에 대한 반례를, 다른 하나는 attention weights의 설명 가능성에 대한 철학적 주장과 한계를 다룬다. 직접적인 동일 명제나 명시적 반박 관계가 아니라서, 요청된 'Jain과 Wallace의 주장' 및 그에 대한 직접 반박으로는 이 두 발췌만으로는 정렬되지 않는다.

## 논증을 제시한 글 · [[reading-33]]
Round and Round We Go! What makes Rotary Positional Encodings useful?

RoPE에 대한 주장은 쿼리와 키가 사실상 모든 원소가 같은 벡터라는 비현실적 단순화에 기대며, 저자들은 그런 감쇠가 실제로 항상 일어나지 않는 사례를 보인다고 말한다.

4쪽 · https://arxiv.org/pdf/2410.06205#page=4

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

Attention 가중치만으로는 모델 행동에 대한 인과적 설명을 만들 수 없다고 말하며, 더 넓게는 모든 관련 변수를 통제·조작할 수 없으면 설명 자체가 불가능하다고 주장한다.

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 독립 검토
두 발췌는 같은 주제(attention/설명 가능성)를 다루지만, 제시된 관계는 성립하지 않습니다. 좌측 발췌는 RoPE의 특정 감쇠 주장에 대해 ‘이 감쇠는 실제로 항상 일어나지 않는다’는 반례를 제시하는 내용이고, 우측 발췌는 attention 층에서 ‘인과적 설명은 불가능하다’는 더 넓은 철학적 결론을 제시합니다. 따라서 좌측이 우측의 ‘Jain과 Wallace의 주장’이나 그 전제에 대한 직접 반박으로 정렬된다고 볼 근거가 없습니다.

## 남은 반론
좌측 텍스트에는 attention 가중치 설명에 대한 직접 반박, 혹은 우측이 언급하는 특정 주장자/전제에 대한 명시적 언급이 없습니다. 반대로 우측도 RoPE의 감쇠 성질이나 후속 수정의 정당화와는 무관하므로, 두 문단을 같은 명제의 직접 대조로 연결할 수 없습니다.

[[argument]] · [[escalations]]
