---
name: reading-1
description: "Attention Is All You Need"
---

# Attention Is All You Need

Ashish Vaswani, Noam Shazeer, Niki Jitendra Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin (2017) · https://arxiv.org/abs/1706.03762

사용자 제공 공개 논문 PDF · OpenAlex · [[category-1]] 트랜스포머·자기주의 · [[concept-1]] 병렬화 · [[concept-2]] 장기 의존성 · [[concept-8]] 위치 정보 · [[concept-16]] 디코딩

## 방법
순환과 합성곱을 제거한 인코더-디코더 구조에서 다중 헤드 자기주의와 위치 인코딩을 사용한 Transformer를 제안하고, WMT 번역과 영어 구문 분석에서 성능과 학습 효율을 비교했다. 어텐션 계산은 스케일드 닷프로덕트와 멀티헤드로 구현하고, 디코더에서는 미래 위치를 마스킹해 자가회귀 성질을 유지했다.

## 논지
이 모델은 오직 어텐션만으로도 순환/합성곱 기반 모델보다 더 잘 병렬화되며 번역 품질도 더 높일 수 있다. 영어-독일어와 영어-프랑스어 번역에서 새 최고 성능을 보였고, 순환 구조 없이도 긴 거리 의존성을 다루는 데 유리하다고 주장한다.

## 근거 · 제공 PDF 1쪽
저자는 Transformer를 순환과 합성곱 없이 오직 attention만으로 구성된 새 시퀀스 변환 모델로 제안하며, 두 번역 과제에서 더 높은 품질과 더 큰 병렬화를 보였다고 요약한다.

https://arxiv.org/abs/1706.03762

## 근거 · 제공 PDF 7쪽
긴 시퀀스에서는 self-attention을 주변 r개 이웃으로만 제한하는 방식을 향후 검토하겠다고 하며, 그 경우 최대 경로 길이가 O(n/r)로 증가한다고 한계를 명시한다.

https://arxiv.org/abs/1706.03762

## 서지와 논증 관계
[[work-w2626778328]]

- [[relation-1]] · 검토 동의 · 보완 → [[work-w1816313093]]
- [[relation-2]] · 검토 동의 · 지지 ← [[work-w2898627924]]
- [[relation-3]] · 검토 동의 · 문헌 소개 ← [[work-w2767989436]]

## 한계
순환 구조를 없애 병렬화와 경로 길이를 줄이는 대신, 저자 자신도 매우 긴 입력에서는 self-attention을 지역 이웃으로 제한하는 방식을 미래 과제로 남겼고, 그 경우 최대 경로 길이는 O(n/r)로 늘어난다고 적었다. 또한 위치 정보를 넣지 않으면 순서 정보를 사용할 수 없으므로 positional encoding이 필요하다.

[[argument]]
