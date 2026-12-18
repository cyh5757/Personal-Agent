---
name: relation-142
description: "판단 유보 · 판단 유보 · 색인 #12 → #29"
---

# 판단 유보 · 판단 유보 · 색인 #12 → #29

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 어텐션 시각화, 충실성, 해석가능성

두 문헌은 모두 attention을 다루지만, 하나는 Transformer에서 raw attention의 설명력 한계를 문제 삼아 후처리 방법을 제안하고, 다른 하나는 NMT에서 attention 기반 구조의 번역 성능과 정렬 특성을 평가하므로 같은 질문에 대한 직접 비교나 상충/지지 관계를 특정하기에 근거가 부족하다.

## 논증을 제시한 글 · [[reading-11]]
Quantifying Attention Flow in Transformers

입력 문장에서는 attention 가중치가 정보 흐름을 추적하는 데 신뢰할 수 없다고 보고, 원시 attention 대신 rollout과 flow 같은 후처리 방법을 제안하며 이 둘이 상보적 시각을 준다고 말한다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 비교 대상 · [[reading-27]]
Effective Approaches to Attention-based Neural Machine Translation

입력 문장에서는 attention을 이용한 번역용 정렬과 가중치 기반 메커니즘의 효과를 검토하고, 전역/국소 attention이 모두 유효하며 국소 attention이 더 좋은 성능을 보였다고 말한다.

1412쪽 · https://aclanthology.org/D15-1166.pdf#page=1

## 독립 검토
두 발췌문은 같은 ‘attention’ 주제를 다루지만, 왼쪽은 Transformer 내부 정보 흐름의 측정과 raw attention의 설명력 한계를 다루는 후처리 방법 제안이며, 오른쪽은 attention 기반 NMT의 전역/국소 구조와 번역 성능을 평가하는 내용이다. 따라서 제시된 ‘같은 질문’에 대한 직접적 지지·반박·조건부 검증 관계를 이 두 문장만으로 연결할 수 없다.

## 남은 반론
오른쪽 발췌문에는 attention이 설명으로 신뢰할 수 없다는 전제에 대한 직접 반박도, 좌측의 rollout/flow와 같은 후속 조건부 검증도 없다. 또한 전역/국소 attention의 효과는 성능 비교이지 설명 가능성 논점과는 다르므로, 관계는 양식상 유사성에 그친다.

[[argument]] · [[escalations]]
