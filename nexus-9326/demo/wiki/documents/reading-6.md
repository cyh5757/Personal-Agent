---
name: reading-6
description: "Neural Machine Translation by Jointly Learning to Align and Translate"
---

# Neural Machine Translation by Jointly Learning to Align and Translate

Dzmitry Bahdanau, Kyunghyun Cho, Yoshua Bengio (2014) · https://arxiv.org/abs/1409.0473

arXiv v7 · [[category-4]] 검증 방법론 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-10]] 해석가능성 · [[concept-12]] 어텐션 시각화

## 방법
인코더-디코더 기계번역에 양방향 RNN 인코더와 소프트 어텐션 정렬을 결합한 RNNsearch를 제안하고, 영어-프랑스어 병렬 코퍼스에서 BLEU와 정성적 정렬 시각화로 RNNencdec와 비교 평가했다. 어텐션 가중치 αij는 각 타깃 단어마다 소스 위치별 중요도를 계산하는 정렬 모델로 직접 학습된다.

## 논지
고정 길이 벡터에 전체 문장을 압축하는 기존 인코더-디코더의 병목을 줄이기 위해, 디코더가 매 시점 관련 소스 부분을 소프트하게 선택하면 긴 문장 번역 성능이 크게 개선되고, 그 가중치는 번역과 잘 맞는 정렬로 해석될 수 있다.

## 근거 · 1쪽
저자는 고정 길이 벡터가 병목이라고 보고, 소스 문장의 관련 부분을 소프트하게 검색하는 확장 모델을 제안하며, 영어-프랑스어 번역에서 기존 방식과 견줄 성능과 합리적인 소프트 정렬을 얻었다고 요약한다.

https://arxiv.org/pdf/1409.0473#page=1

## 근거 · 8쪽
정렬 방식의 한계로, 저자는 자신의 방법이 번역에서는 괜찮지만 각 출력 단어마다 입력 전체의 가중치를 계산해야 하므로 계산 부담이 있고 다른 과제에선 적용이 제한될 수 있다고 명시한다.

https://arxiv.org/pdf/1409.0473#page=8

## 서지와 논증 관계
[[work-w2133564696]]

- [[relation-5]] · 판단 유보 · 판단 유보 ← [[work-w2968210605]]
- [[relation-22]] · 검토 동의 · 확장 ← [[work-w1514535095]]
- [[relation-33]] · 검토 동의 · 문헌 소개 → [[work-w2064675550]]
- [[relation-38]] · 판단 유보 · 판단 유보 ← [[work-w2118463056]]
- [[relation-41]] · 판단 유보 · 지지 ← [[work-w3187418919]]
- [[relation-42]] · 판단 유보 · 지지 ← [[work-w3022265721]]
- [[relation-43]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-44]] · 판단 유보 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-45]] · 판단 유보 · 문헌 소개 ← [[work-w3125508822]]
- [[relation-46]] · 판단 유보 · 판단 유보 ← [[work-w1544827683]]
- [[relation-47]] · 판단 유보 · 판단 유보 ← [[work-w3011574394]]
- [[relation-48]] · 판단 유보 · 판단 유보 ← [[work-w3021385998]]
- [[relation-49]] · 판단 유보 · 판단 유보 ← [[work-w1902237438]]
- [[relation-50]] · 판단 유보 · 판단 유보 ← [[work-w2253795368]]
- [[relation-216]] · 판단 유보 · 판단 유보 ← [[work-w7160133748]]
- [[relation-217]] · 판단 유보 · 판단 유보 ← [[work-w3037620288]]
- [[relation-218]] · 판단 유보 · 판단 유보 ← [[work-w3138698537]]

## 한계
소프트 정렬은 번역의 정렬을 보여 주지만, 저자도 이 방식은 각 타깃 단어마다 소스의 모든 단어에 대한 가중치를 계산해야 하므로 계산 비용이 크고, 번역 과제에서는 덜 심각하지만 다른 과제에는 적용성이 제한될 수 있다고 적었다. 또한 미지어/희귀어 처리는 여전히 미래 과제로 남아 있다.

[[argument]]
