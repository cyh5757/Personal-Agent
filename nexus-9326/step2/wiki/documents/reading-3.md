---
name: reading-3
description: "Parallel Attention Mechanisms in Neural Machine Translation"
---

# Parallel Attention Mechanisms in Neural Machine Translation

Julian Richard Medina, Jugal Kumar Kalita (2018) · https://arxiv.org/abs/1810.12427

arXiv v1 · [[category-1]] 트랜스포머·자기주의 · [[concept-1]] 병렬화 · [[concept-3]] 성능 향상 · [[concept-6]] 인코더-디코더 · [[concept-13]] 순환 구조 제거

## 방법
Transformer의 인코더 쪽에 있던 순차적 attention 층들을 여러 병렬 인코딩 브랜치로 바꾸고, 그 출력들을 덧셈·concat·추가 attention 방식으로 결합한 AAPA/ACPA/APA 변형 모델을 IWSLT 2014와 WMT 데이터셋에서 BLEU와 단일 GPU 실행시간으로 비교했다.

## 논지
저자는 인코더의 순차 연산을 더 줄이면 학습 시간이 줄고 성능도 유지되거나 향상될 수 있다고 주장하며, 실제로 병렬 인코더 변형이 Transformer보다 IWSLT 2014에서 더 높은 BLEU를 보이고 번역의 새 최고 성능을 달성했다고 보고한다.

## 근거 · 1쪽
초록에서 저자는 encoder-decoder attention 기반 Transformer의 순차 모듈을 병렬화해 학습 시간을 줄이고 BLEU를 크게 높이며, English-German과 English-French 번역에서 새 state of the art를 얻었다고 요약한다.

https://arxiv.org/pdf/1810.12427#page=1

## 근거 · 6쪽
결론에서 저자는 순차 연산 제거라는 목표를 이어가며, 새 병렬 Transformer가 번역에서 새로운 최고 성능을 달성했지만 결과는 도구킷 구현에 의존한다고 밝힌다.

https://arxiv.org/pdf/1810.12427#page=6

## 서지와 논증 관계
[[work-w2898627924]]

- [[relation-2]] · 검토 동의 · 지지 → [[work-w2626778328]]
- [[relation-5]] · 판단 유보 · 판단 유보 → [[work-w2767989436]]
- [[relation-6]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]

## 한계
병렬화한 모델은 IWSLT에서는 우수했지만 WMT에서는 Transformer와 비슷한 수준에 그쳤고, 일부 실험에서는 더 큰 Transformer보다 약간 느렸다. 또한 병렬 브랜치 수를 줄이면 실행시간은 선형으로 감소하지만 설정에 따라 성능과 속도의 절충이 남는다.

[[argument]]
