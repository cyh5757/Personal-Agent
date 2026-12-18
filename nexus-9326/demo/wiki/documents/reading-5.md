---
name: reading-5
description: "Reasoning about Entailment with Neural Attention"
---

# Reasoning about Entailment with Neural Attention

Tim Rocktäschel, Edward Grefenstette, Karl Moritz Hermann, Tomáš Kočiský, Phil Blunsom (2015) · https://arxiv.org/abs/1509.06664

arXiv v4 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-12]] 어텐션 시각화 · [[concept-10]] 해석가능성 · [[concept-2]] 설명성

## 방법
SNLI에서 LSTM 기반 문장쌍 분류기를 만들고, 조건부 인코딩·word-by-word attention·양방향 attention을 비교하며 정확도를 평가했다. 또한 attention 가중치를 정성적으로 시각화해 어떤 단어/구에 주의를 두는지 분석했다.

## 논지
어텐션을 더하면 텍스트 함의 인식 성능이 좋아지고, 가중치 시각화에서 단어·구 수준의 추론처럼 보이는 패턴이 나타난다. 특히 word-by-word attention은 더 세밀한 정렬을 제공해 성능을 추가로 높였다.

## 근거 · 1쪽
저자들은 두 문장을 읽는 LSTM 함함의 함의 판정 모델에 word-by-word attention을 더했고, 대규모 함의 데이터셋에서 이전 신경 모델과 수작업 특징 분류기를 모두 능가했다고 주장한다.

https://arxiv.org/pdf/1509.06664#page=1

## 근거 · 6쪽
저자들은 attention 가중치 해석은 주의가 필요하며, 모델이 attention으로 얻은 표현에만 의존하도록 강제된 것은 아니라고 명시한다.

https://arxiv.org/pdf/1509.06664#page=6

## 서지와 논증 관계
[[work-w2118463056]]

- [[relation-4]] · 판단 유보 · 반박 ← [[work-w2968210605]]
- [[relation-21]] · 검토 동의 · 보완 → [[work-w1514535095]]
- [[relation-32]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]
- [[relation-38]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-39]] · 판단 유보 · 판단 유보 ← [[work-w3022265721]]
- [[relation-40]] · 판단 유보 · 지지 ← [[work-w3125508822]]
- [[relation-125]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]
- [[relation-143]] · 검토 동의 · 지지 → [[work-w1902237438]]
- [[relation-163]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]
- [[relation-177]] · 판단 유보 · 판단 유보 ← [[work-w3037620288]]

## 한계
이 논문은 attention 가중치가 설명으로서 충실한지에 대한 직접 검증은 하지 않는다. 저자도 attention 해석은 조심해야 하며, 모델이 attention에만 의존하도록 강제된 것은 아니라고 밝혔다. 양방향 attention은 성능 향상을 거의 주지 않았다.

[[argument]]
