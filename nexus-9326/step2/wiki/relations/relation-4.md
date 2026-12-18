---
name: relation-4
description: "판단 유보 · 판단 유보 · 색인 #16 → #5"
---

# 판단 유보 · 판단 유보 · 색인 #16 → #5

비교 대상으로 고른 이유 · 직접 인용

두 발췌는 모두 기계번역 성능 개선을 다루지만, 하나는 recurrence 없이 self-attention으로 병렬화와 성능을 얻는 Transformer 구조이고 다른 하나는 희귀어 처리를 위한 subword 표현이다. 조건과 한계도 서로 다르며, target은 open-vocabulary와 rare-word 번역의 범위, source는 Transformer의 수렴 비용과 후속 변형의 개선을 말한다. 따라서 같은 시험 가능한 명제를 직접 대조할 근거가 부족하다.

## 논증을 제시한 글 · [[reading-4]]
Weighted Transformer Network for Machine Translation

순환과 convolution을 제거한 self-attention 기반 Transformer가 병렬화를 가능하게 하고 번역 성능을 높인다는 요지다. 다만 이 발췌는 파라미터와 학습 반복이 많고, 후속 변형은 성능과 수렴 속도를 더 개선했다고 말한다.

1쪽 · https://arxiv.org/pdf/1711.02132#page=1

## 비교 대상 · [[reading-2]]
Neural Machine Translation of Rare Words with Subword Units

희귀어와 미등록어를 subword unit으로 인코딩하면 NMT가 open-vocabulary 번역을 할 수 있고, 여러 segmentation 방식이 WMT 15 English→German/English→Russian에서 back-off dictionary baseline을 능가한다.

1715쪽 · https://aclanthology.org/P16-1162.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌은 모두 기계번역 성능 향상을 다루지만, 하나는 비순환 트랜스포머 변형의 학습 병렬성과 수렴 속도를, 다른 하나는 서브워드 분절을 통한 개방 어휘 번역을 설명하므로 동일한 정확한 주장으로 직접 대응되지 않는다.

두 인용문은 모두 기계번역을 다루지만, 왼쪽은 수정된 주의 층을 가진 트랜스포머의 BLEU 향상과 수렴 속도 개선을 말하고, 오른쪽은 희귀·미지어를 서브워드로 인코딩해 개방 어휘 번역을 가능하게 하는 방법과 백오프 사전 대비 성능을 말한다. 따라서 동일한 정확한 주장에 대한 직접 대응이 아니라 주제만 유사한 별개 결과이다.

## 독립 검토
두 발췌는 각각 self-attention 기반 Transformer의 병렬화·수렴 한계와 subword를 통한 open-vocabulary 번역을 다뤄, 같은 시험 가능한 명제를 직접 비교할 근거가 부족합니다.

## 남은 반론
하나는 구조적 계산 병렬성과 수렴 비용, 다른 하나는 희귀어 처리의 표현 전략이어서, 공통된 조건에서 동일한 성능 주장으로 연결되는 경계가 보이지 않습니다.

[[argument]] · [[escalations]]
