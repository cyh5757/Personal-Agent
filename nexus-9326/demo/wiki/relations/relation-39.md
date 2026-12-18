---
name: relation-39
description: "판단 유보 · 판단 유보 · 색인 #12 → #5"
---

# 판단 유보 · 판단 유보 · 색인 #12 → #5

비교 대상으로 고른 이유 · 직접 인용

두 문헌 모두 attention을 해석 도구로 쓰되 한계를 경고한다는 점은 같지만, 하나는 Transformer의 층간 정보 혼합 때문에 attention weight 자체가 설명으로 신뢰하기 어렵고 이를 보정하는 rollout/flow를 제안하는 반면, 다른 하나는 entailment 모델의 특정 사례를 시각적으로 설명하는 데 초점을 두어 설명력의 일반성이나 직접 반박을 다루지 않는다. 따라서 동일한 좁은 명제에 대한 직접적 지지·반박 관계로 맞추기 어렵고, 조건과 질문이 달라 비교는 가능하나 결론은 보류된다.

## 논증을 제시한 글 · [[reading-11]]
Quantifying Attention Flow in Transformers

주의가 설명이라고 단정하는 것은 부정확하며, attention weight는 self-attention 층이 깊어질수록 정보가 섞여 설명용 probe로 신뢰하기 어렵다고 본다. 대신 attention rollout과 attention flow로 입력 토큰까지의 흐름을 근사하며, 이는 raw attention보다 중요도 점수와의 상관이 높다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 비교 대상 · [[reading-5]]
Reasoning about Entailment with Neural Attention

attention weight의 해석은 주의가 필요하지만, qualitative analysis를 통해 모델이 문장쌍의 entailment/contradiction을 다루는 reasoning 능력을 보인다고 제시한다. 또한 attention이 출력 representation에만 강제되지 않으므로 해석은 조심해야 한다.

1쪽 · https://arxiv.org/pdf/1509.06664#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌 모두 attention을 해석에 쓸 수 있다는 범위의 주장과 경고를 담지만, 하나는 Transformer에서 원시 attention의 신뢰성 문제와 후처리 방법의 보완성을 다루고 다른 하나는 RTE 모델의 예시 시각화에서 정성적 해석의 한계를 말해 직접 대응되지 않는다. 따라서 동일한 정확한 주장으로 정렬하기에 근거가 부족하다.

두 문헌은 모두 attention 가중치의 해석 가능성을 언급하지만, 제시된 대응은 동일한 정확한 주장으로 정렬되지 않습니다. 왼쪽은 Transformer에서 원시 attention이 신뢰하기 어렵고 rollout/flow가 보완적 관점을 제공하며 중요도 점수와의 상관이 더 높다는 ‘후처리 기법 제안+비교 결과’이고, 오른쪽은 RTE 예시에서 attention 패턴을 시각화해 정성적으로 논의하되 해석은 조심해야 한다는 ‘사례적 관찰+주의’입니다. 따라서 직접 반박이나 동일 명제의 검증으로 보기에는 근거가 부족합니다.

## 독립 검토
두 문헌은 모두 attention 해석의 유용성과 한계를 말하지만, 하나는 Transformer에서 raw attention이 설명 프로브로 불안정하다고 주장하고 다른 하나는 entailment 모델의 qualitative analysis로 reasoning 능력을 보인다고 제시해 직접 반박 관계가 아닙니다.

## 남은 반론
두 번째 문헌은 attention weight 해석을 조심해야 한다고만 말할 뿐, 첫 번째 문헌의 ‘attention weight 자체는 신뢰하기 어렵다’는 특정 전제를 직접 겨냥해 반박한 명시적 문장은 없습니다.

[[argument]] · [[escalations]]
