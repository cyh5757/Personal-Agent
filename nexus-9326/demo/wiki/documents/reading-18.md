---
name: reading-18
description: "Teaching Machines to Read and Comprehend"
---

# Teaching Machines to Read and Comprehend

Karl Moritz Hermann, Tomáš Kočiský, Edward Grefenstette, Lasse Espeholt, Will Kay, Mustafa Suleyman, Phil Blunsom (2015) · https://arxiv.org/abs/1506.03340

arXiv v3 · [[category-4]] 검증 방법론 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-12]] 어텐션 시각화 · [[concept-10]] 해석가능성

## 방법
CNN과 Daily Mail 기사에서 요약 bullet을 문장별로 Cloze 형태의 문항으로 바꾸고, 개체 마스킹과 무작위 재배치를 적용해 대규모 문서-질문-정답 데이터를 만든 뒤, Deep LSTM Reader/Attentive Reader/Impatient Reader와 전통적 프레임 의미 역할·단어 거리 기준선을 비교했다(블록 10, 15, 17, 37).

## 논지
이 논문은 attention 기반 신경망이 긴 문서에서 질문과 답을 연결하는 데 유리하며, 어텐션을 통해 모델이 문서의 중요한 부분에 집중하고 그 과정을 시각화할 수 있다고 주장한다. 실제로 Attentive Reader와 Impatient Reader가 두 코퍼스에서 가장 높은 정확도를 보였고, 저자들은 attention이 성능의 핵심 기여 요소라고 결론짓는다(블록 35, 41, 46).

## 근거 · 2쪽
새로운 방법으로 기사 요약 bullet을 문서-질문-정답 삼중항으로 바꾸어 대규모 감독 학습용 독해 코퍼스를 만들었고, 개체 마스킹과 무작위 재배치로 문서 없이는 풀기 어렵게 만들었다.

https://arxiv.org/pdf/1506.03340#page=2

## 근거 · 7쪽
실험에서 Attentive Reader와 Impatient Reader가 CNN과 Daily Mail 모두에서 가장 높은 정확도를 보였고, 특히 attention이 없는 Uniform Reader보다 성능이 좋았다.

https://arxiv.org/pdf/1506.03340#page=7

## 서지와 논증 관계
[[work-w1544827683]]

- [[relation-46]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-62]] · 검토 동의 · 문헌 소개 ← [[work-w2934842096]]
- [[relation-92]] · 검토 동의 · 보완 ← [[work-w1525961042]]
- [[relation-95]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-123]] · 검토 동의 · 지지 ← [[work-w1514535095]]
- [[relation-124]] · 판단 유보 · 판단 유보 → [[work-w1902237438]]
- [[relation-125]] · 판단 유보 · 판단 유보 ← [[work-w2118463056]]
- [[relation-148]] · 판단 유보 · 판단 유보 ← [[work-w2253795368]]
- [[relation-162]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]
- [[relation-178]] · 판단 유보 · 판단 유보 ← [[work-w3037620288]]
- [[relation-206]] · 판단 유보 · 판단 유보 ← [[work-w3022265721]]
- [[relation-214]] · 판단 유보 · 판단 유보 ← [[work-w7152006522]]

## 한계
저자들도 모든 질문을 풀지는 못하며, 긴 거리 참조와 복잡한 추론이 필요한 경우에는 아직 한계가 있다고 적는다. 또 익명화된 데이터에는 애매한 질문이 남아 있어 여러 정답이 가능하거나, 개체 군집화 오류 때문에 정답 개체를 놓치는 사례가 있다고 보고한다(블록 47, 59, 60).

[[argument]]
