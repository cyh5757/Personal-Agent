---
name: reading-27
description: "Effective Approaches to Attention-based Neural Machine Translation"
---

# Effective Approaches to Attention-based Neural Machine Translation

Minh-Thang Luong, Hieu Pham, Christopher D. Manning (2015) · https://aclanthology.org/D15-1166/

ACL Anthology · [[category-4]] 검증 방법론 · [[concept-1]] attention 가중치 · [[concept-12]] 어텐션 시각화 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성

## 방법
글로벌 attention과 로컬 attention을 가진 순환신경망 기반 NMT를 구성해, WMT 영어-독일어 번역에서 BLEU와 AER로 성능과 정렬 품질을 평가했다. 입력 피딩, 서로 다른 alignment score 함수, 긴 문장 성능, 예제 번역을 추가 분석했다.

## 논지
attention을 모든 소스 위치에 두는 전역 방식과 일부 위치만 보는 지역 방식 모두 번역 성능을 높이며, 특히 지역 attention과 입력 피딩이 비주의의 기준선보다 번역 품질을 크게 개선하고 정렬도 유용하게 만든다.

## 근거 · 1412쪽
전역 attention은 모든 소스 단어를, 지역 attention은 소스의 일부 구간만을 본다는 두 종류의 attention 모델을 제안하고 WMT 영어-독일어 양방향 번역에서 둘 다 유효함을 보였으며, 로컬 attention은 비-attention 기준선 대비 최대 5.0 BLEU 향상을 냈다.

https://aclanthology.org/D15-1166.pdf#page=1

## 근거 · 1419쪽
정렬 품질 평가에서 local attention 계열이 global보다 낮은 AER를 보였지만, AER와 번역 점수의 상관은 높지 않다고 지적했다. 이로부터 attention이 항상 번역 성능과 동일한 수준의 정렬 품질을 보장하는 것은 아님을 시사한다.

https://aclanthology.org/D15-1166.pdf#page=8

## 서지와 논증 관계
[[work-w1902237438]]

- [[relation-29]] · 판단 유보 · 판단 유보 → [[work-w1514535095]]
- [[relation-49]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-79]] · 판단 유보 · 문헌 소개 ← [[work-w4285175926]]
- [[relation-124]] · 판단 유보 · 판단 유보 ← [[work-w1544827683]]
- [[relation-142]] · 판단 유보 · 판단 유보 ← [[work-w3022265721]]
- [[relation-143]] · 검토 동의 · 지지 ← [[work-w2118463056]]
- [[relation-146]] · 판단 유보 · 판단 유보 ← [[work-w2253795368]]
- [[relation-215]] · 판단 유보 · 판단 유보 ← [[work-w7152006522]]

## 한계
저자들은 지역 attention이 계산 비용을 줄인다고 보지만, 전역 attention은 긴 입력에서 비싸고 비실용적일 수 있으며, alignment 품질(AER)과 번역 점수는 완전히 일치하지 않는다고 밝혔다. 또한 concat 정렬함수는 이 구현에서 성능이 좋지 않아 추가 분석이 필요하다고 적었다.

[[argument]]
