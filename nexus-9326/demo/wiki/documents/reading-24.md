---
name: reading-24
description: "Making AI Understandable for Humans : the Plausibility of Attention-Based Explanations in Natural Language Processing"
---

# Making AI Understandable for Humans : the Plausibility of Attention-Based Explanations in Natural Language Processing

Duc Hau Nguyen (2024) · https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf

HAL · 박사 학위 논문 · [[category-2]] 설명 가능성 논쟁 · [[concept-4]] 개연성 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-12]] 어텐션 시각화

## 방법
NLP 분류·NLI 과제에서 attention 지도와 인간 주석/휴리스틱 지도를 비교하고, morphosyntactic filtering 및 손실함수 제약(supervision, semi-supervision, regularization)과 contextualization 구조를 바꿔 AUPRC·AUROC·F-score로 평가함.

## 논지
이 논문은 attention 기반 설명의 핵심 문제를 충실성보다 개연성에 두고, 인간에게 유용한 설명인지 평가했다. 저자는 attention 지도가 post-hoc 설명보다 경쟁력 있는 개연성을 보이지만, 단어 전반에 확산되는 경향 때문에 그대로는 인간 주석과 잘 맞지 않으므로, 형태통사 필터링과 손실 제약, 그리고 contextualization 구조 조정으로 개연성을 높일 수 있다고 주장한다.

## 근거 · 18쪽
저자는 attention 설명의 두 핵심 평가 기준을 충실성과 개연성으로 두고, 최근 논의가 충실성에 치우쳤다고 문제를 제기하며 이 논문은 개연성에 초점을 맞춘다고 밝힌다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=18

## 근거 · 19쪽
저자는 형태통사 필터링과 세 가지 제약 기법이 attention의 가중치를 바꾸면서도 분류 정확도를 동시에 유지하도록 설계되었고, 여러 데이터셋에서 성공했다고 요약한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=19

## 근거 · 45쪽
연구 질문은 비전문가에게도 attention map이 plausibly 설명이 될 수 있는지이며, 복잡한 Transformer 대신 단일 헤드·단일 층 attention 모델로 설명 추출을 단순화해 조사한다고 밝힌다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=45

## 근거 · 68쪽
3장은 attention map의 개연성을 높이기 위해 비NVA 토큰의 attention 가중치를 필터링하는 morphosyntactic filter를 제안하며, 이것이 attention map뿐 아니라 gradient-based 설명에도 개연성을 개선한다고 적는다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=68

## 근거 · 78쪽
기존 attention 비슷한 word-by-word 방식과 달리, 저자들은 학습 없이 heuristic explanation을 설계하고 GloVe 임베딩의 코사인 유사도 합으로 토큰 점수를 계산한 뒤 softmax로 정규화했다고 설명한다. 이 점수는 morphosyntactic filter를 통과한 토큰에만 적용된다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=78

## 근거 · 83쪽
실험에서 attention에 posterior filtering을 적용하면 AUROC가 0.648에서 0.717로 오르고, gradient-based map에도 0.696에서 0.714로 오르며, prior filtering은 AUROC 0.726과 accuracy 0.796으로 attention 기준 0.648/0.783보다 더 좋았다. 그러나 저자들은 이 필터가 e-SNLI와 특정 주석 규칙에 묶여 있어 다른 과제에는 일반화가 어렵다고 한계를 명시한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=83

## 근거 · 125쪽
저자는 깊은 bi-LSTM contextualization이 attention map의 개연성을 개선하지 못하며, 제약을 추가해도 얕은 모델 수준을 넘지 못했다고 요약한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=125

## 근거 · 126쪽
저자는 이 결과가 분류 태스크에만 국한된 실험 범위의 결론이며, 다른 태스크와 더 복잡한 데이터에서는 추가 검증이 필요하다고 명시한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=126

## 근거 · 165쪽
이 학위논문은 NLP에서 attention 메커니즘이 사용자에게 이해하기 쉽고 개연적인 설명을 제공할 잠재력을 검토한다는 문제의식을 제시한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=165

## 근거 · 165쪽
저자는 attention이 문장 내 모든 단어에 퍼져 개연성이 낮다고 보고, 형태통사 필터링과 엔트로피·지도/비지도 정규화를 통해 더 일반화 가능한 설명을 만들려 한다.

https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=165

## 서지와 논증 관계
[[work-w7152006522]]

- [[relation-17]] · 판단 유보 · 반박 → [[work-w2968210605]]
- [[relation-28]] · 판단 유보 · 지지 → [[work-w1514535095]]
- [[relation-68]] · 검토 동의 · 조건 한정 → [[work-w2934842096]]
- [[relation-76]] · 판단 유보 · 반박 → [[work-w4285175926]]
- [[relation-97]] · 검토 동의 · 문헌 소개 → [[work-w1840435438]]
- [[relation-98]] · 검토 동의 · 관점 차이 → [[work-w3021385998]]
- [[relation-213]] · 판단 유보 · 판단 유보 → [[work-w4396648991]]
- [[relation-214]] · 판단 유보 · 판단 유보 → [[work-w1544827683]]
- [[relation-215]] · 판단 유보 · 판단 유보 → [[work-w1902237438]]

## 한계
attention을 설명으로 쓰는 가능성을 긍정적으로 조정하는 전략을 제시하지만, 이것이 attention이 본질적으로 충실한 설명이라는 뜻은 아니며, 특히 문맥화가 강한 모델에서는 설명성이 저하된다는 한계가 남는다.

[[argument]]
