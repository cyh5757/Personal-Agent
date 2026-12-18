---
name: reading-31
description: "Function Vectors in Large Language Models"
---

# Function Vectors in Large Language Models

Eric Todd, Millicent Li, Arnab Sen Sharma, Aaron Mueller, Byron Wallace, David Bau (2024) · https://arxiv.org/abs/2310.15213

arXiv v2 · [[category-5]] 인과·개입 분석 · [[concept-5]] 인과성 · [[concept-6]] 개입 · [[concept-1]] attention 가중치 · [[concept-14]] 내부표상

## 방법
인과 매개 분석과 activation patching으로 ICL에서 여러 attention head의 평균 기여를 계산하고, 그 합으로 기능 벡터를 만든 뒤 zero-shot·잡음 라벨·자연문맥에 주입해 효과를 측정함.

## 논지
소수의 attention head가 in-context learning의 과제를 운반하는 압축된 기능 벡터를 형성하며, 이 벡터는 중간층에서 강한 인과 효과를 보이고 맥락이 달라도 과제 실행을 유도한다는 결론을 제시함.

## 근거 · 2쪽
이 연구는 causal mediation analysis와 activation patching으로 여러 attention head의 인과적 기여를 찾아, 그 평균 출력을 합친 기능 벡터를 정의한다는 방법을 제시한다.

https://arxiv.org/pdf/2310.15213#page=2

## 근거 · 5쪽
저자들은 zero-shot 결과에서 후기 층으로 갈수록 인과 효과가 급격히 약해지므로 기능 벡터가 단순한 선형 오프셋이 아니라 중간층의 비선형 계산을 유도한다고 주장한다.

https://arxiv.org/pdf/2310.15213#page=5

## 근거 · 43쪽
저자들은 여러 작업에서 상위 causal effect를 가진 attention heads의 가중치가 few-shot 예시의 출력 토큰에 강하게 집중하는 패턴을 보이며, 이는 induction heads와 유사한 양상이라고 설명한다.

https://arxiv.org/pdf/2310.15213#page=43

## 근거 · 44쪽
상위 AIE head 중 일부만 prefix-matching 점수도 높고, 다른 많은 head는 그렇지 않아, induction heads만으로 함수벡터 형성을 설명할 수 없다고 저자들은 본다.

https://arxiv.org/pdf/2310.15213#page=44

## 서지와 논증 관계
[[work-w4387946951]]

- [[relation-18]] · 판단 유보 · 반박 → [[work-w2968210605]]
- [[relation-72]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-83]] · 판단 유보 · 판단 유보 → [[work-w4285175926]]
- [[relation-138]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]
- [[relation-140]] · 판단 유보 · 관점 차이 → [[work-w3030406438]]
- [[relation-158]] · 판단 유보 · 판단 유보 → [[work-w4386794314]]
- [[relation-175]] · 판단 유보 · 판단 유보 → [[work-w7133241667]]
- [[relation-186]] · 판단 유보 · 판단 유보 ← [[work-w7135020037]]

## 한계
효과는 모든 작업에서 동일하지 않으며, 후반 레이어에서는 성능이 떨어지거나 일부 작업에서는 효과가 약하다. 또 attention head의 높은 AIE가 항상 전형적 induction head의 prefix-matching과 일치하지 않아, 이 메커니즘을 단순한 복사 헤드로 환원할 수는 없지만 해석은 완전하지 않다(블록 213, 218).

[[argument]]
