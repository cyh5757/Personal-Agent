---
name: reading-16
description: "Attention Can Reflect Syntactic Structure (If You Let It)"
---

# Attention Can Reflect Syntactic Structure (If You Let It)

Vinit Ravishankar, Artur Kulmizev, Mostafa Abdou, Anders Søgaard, Joakim Nivre (2021) · https://aclanthology.org/2021.eacl-main.264/

ACL Anthology · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-6]] 개입

## 방법
mBERT의 18개 언어 PUD treebank에서 attention head별 Chu-Liu-Edmonds 최대신장트리로 의존구문 트리를 복원해 UUAS를 측정하고, 추가로 의존구문 파싱 목표로 fine-tuning한 뒤 KEY/QUERY/KQ/VALUE/DENSE/NONE 같은 파라미터 고정 실험으로 어떤 성분이 구조를 학습하는지 비교했다.

## 논지
이 논문은 attention이 조건에 따라 의존구문 구조를 실제로 반영할 수 있다고 주장한다. 사전학습 mBERT의 attention만으로도 여러 언어에서 우연 수준을 넘는 트리 복원이 가능했고, 구문 파싱으로 fine-tuning하면 복원 성능이 크게 오르며, 특히 Value 쪽이 구조 반영에 가장 유리하다고 본다. 다만 Key/Query는 기대만큼 강하지 않았고, 언어에 따라 토크나이제이션과 형태론 차이가 성능을 크게 흔들어 attention을 곧바로 보편적 설명으로 일반화하기는 어렵다고 결론낸다.

## 근거 · 3031쪽
18개 언어에서 mBERT attention head로 의존구문 트리를 디코딩하는 실험을 하며, full tree가 단일 head에서 baseline 이상으로 복원되고 관계가 언어를 넘어 같은 head에 의해 추적되는 경우가 있음을 보고한다.

https://aclanthology.org/2021.eacl-main.264.pdf#page=1

## 근거 · 3039쪽
구문 파싱 목표로 fine-tuning하면 attention에서 더 투명하게 디코딩 가능한 구조가 저장되지만, Key/Query보다 Value가 더 faithful한 표현을 만들고, 어떤 파라미터가 정보를 저장하는지 아직 완전히 분명하지 않다고 적는다.

https://aclanthology.org/2021.eacl-main.264.pdf#page=9

## 서지와 논증 관계
[[work-w3125508822]]

- [[relation-15]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-27]] · 판단 유보 · 판단 유보 → [[work-w1514535095]]
- [[relation-35]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]
- [[relation-40]] · 판단 유보 · 지지 → [[work-w2118463056]]
- [[relation-45]] · 판단 유보 · 문헌 소개 → [[work-w2133564696]]
- [[relation-60]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-210]] · 판단 유보 · 보완 ← [[work-w4285175926]]
- [[relation-220]] · 판단 유보 · 판단 유보 → [[work-w2977162702]]
- [[relation-221]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]

## 한계
한계는 (1) 사전학습 attention의 트리 복원 정확도가 대체로 50–60% 근처에 머물러 완전한 구조 설명으로는 부족하고, (2) 일본어·중국어·한국어처럼 토크나이제이션 영향이 큰 언어에서는 해석이 불안정하며, (3) fine-tuning 후에도 Key/Query가 평균적으로는 큰 개선을 만들지 못해 attention weight 자체가 구조의 유일하거나 가장 투명한 저장소라고 말할 수 없다는 점이다.

[[argument]]
