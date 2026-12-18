---
name: reading-1
description: "Attention Is All You Need"
---

# Attention Is All You Need

Ashish Vaswani, Noam Shazeer, Niki Jitendra Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin (2017) · https://arxiv.org/abs/1706.03762

사용자 제공 공개 논문 PDF · OpenAlex · [[category-6]] 비교·한계 · [[concept-3]] 트랜스포머 · [[concept-7]] 자기어텐션 · [[concept-8]] 멀티헤드 · [[concept-5]] 병렬화

## 방법
인코더-디코더 틀을 유지하되 순환과 합성곱을 제거하고, 인코더·디코더에 다층 자기어텐션과 위치 인코딩, 멀티헤드 어텐션, 위치별 FFN, 마스킹 디코더를 쌓아 기계번역과 구문분석에서 평가했다.

## 논지
이 논문은 순환 구조나 합성곱 없이 어텐션만으로도 입력·출력의 장거리 의존을 잘 포착하며, 더 큰 병렬화와 더 빠른 학습으로 번역 성능을 높일 수 있다고 주장한다. WMT14 영어-독어와 영어-불어에서 기존 최고 성능을 넘었고, 독어에서는 28.4 BLEU, 불어에서는 41.8 BLEU를 달성했다.

## 근거 · 제공 PDF 1쪽
저자들은 순환을 버리고 어텐션만 사용하는 Transformer를 제안하며, 번역 실험에서 더 높은 품질과 더 큰 병렬화를 보였다고 요약한다.

https://arxiv.org/abs/1706.03762

## 근거 · 제공 PDF 6쪽
표 1에서 자기어텐션은 층당 복잡도 O(n^2·d), 순차 연산 O(1), 최대 경로 길이 O(1)로 제시되지만, 긴 입력을 다루는 효율 문제를 줄이기 위한 국소 제한 어텐션도 함께 언급된다.

https://arxiv.org/abs/1706.03762

## 서지와 논증 관계
[[work-w2626778328]]

- [[relation-1]] · 판단 유보 · 판단 유보 → [[work-w1793121960]]
- [[relation-2]] · 판단 유보 · 판단 유보 → [[work-w1810943226]]
- [[relation-3]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-4]] · 판단 유보 · 판단 유보 → [[work-w1869752048]]
- [[relation-5]] · 판단 유보 · 지지 ← [[work-w3138516171]]
- [[relation-6]] · 판단 유보 · 판단 유보 ← [[work-w3177828909]]
- [[relation-7]] · 판단 유보 · 지지 ← [[work-w3030520226]]
- [[relation-8]] · 판단 유보 · 판단 유보 ← [[work-w4384918448]]
- [[relation-9]] · 판단 유보 · 판단 유보 ← [[work-w2898627924]]
- [[relation-10]] · 판단 유보 · 판단 유보 ← [[work-w2767989436]]
- [[relation-44]] · 판단 유보 · 지지 ← [[work-w2963542740]]
- [[relation-45]] · 판단 유보 · 지지 ← [[work-w2966683369]]

## 한계
저자들은 자기어텐션이 모든 위치 쌍을 연결하는 대신 계산량이 O(n^2)로 커질 수 있고, 긴 입력에서는 국소/제한 어텐션 같은 변형을 후속 과제로 제안한다. 또한 위치 정보를 별도로 주입해야 하며, 멀리 떨어진 위치를 다루는 효율성은 제한될 수 있다고 본다.

[[argument]]
