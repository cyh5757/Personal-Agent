---
name: relation-210
description: "보완 · 판단 유보 · 색인 #15 → #18"
---

# 보완 · 판단 유보 · 색인 #15 → #18

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성

좌측은 attention이 설명이 될 수 없다는 초기 논쟁의 핵심 주장과 이에 대한 직접 반박을 요약하고, 우측은 조건을 바꿔 attention이 특정 구조를 반영하는지 시험한 후속 실험을 제시한다. 둘 다 ‘attention 패턴이 무엇을 반영하는가’라는 같은 질문을 다루지만, 좌측은 설명 타당성에 대한 논쟁의 전제와 한계를, 우측은 명시적 통사 지도와 파라미터 고정 조건에서 구조가 더 잘 드러난다는 경험적 근거를 제공한다. 다만 우측은 예측 설명 가능성 자체를 직접 평가하지 않으므로, 좌측의 반박을 곧바로 지지하거나 refutes한다고 보기는 어렵다.

## 논증을 제시한 글 · [[reading-14]]
Is Attention Explanation? An Introduction to the Debate

Jain과 Wallace는 주의 가중치와 다른 설명 방법의 상관이 낮고, 가중치를 바꿔도 예측이 거의 변하지 않는다는 관찰에서 attention을 설명 수단으로 볼 수 없다고 결론짓는다. Wiegreffe와 Pinter는 첫 번째 관찰은 수용하지만, 두 번째는 실제로는 재학습이 없는 가중치 조작이라 진짜 attention-based model이 아니며, 또 attention은 유일한 설명이 아니라는 점을 들어 이 결론에 이의를 제기한다.

3890쪽 · https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 비교 대상 · [[reading-16]]
Attention Can Reflect Syntactic Structure (If You Let It)

표현된 주의 패턴이 통사 구조를 반영할 수 있는지 검증하기 위해, 다국어 BERT를 18개 언어에서 해독하고 파싱 목적의 fine-tuning과 일부 파라미터 고정 실험을 수행했으며, 그 결과 attention에서 의존 구문 구조가 더 잘 복원되고 어떤 파라미터를 학습하느냐에 따라 구조가 저장되는 양상이 달라진다고 본다.

3039쪽 · https://aclanthology.org/2021.eacl-main.264.pdf#page=9

## 최초 제안과 이견 · 지지
소스는 Jain과 Wallace의 ‘주의력은 설명이 될 수 없다’는 결론에 대한 직접 반박의 범위를 정리하고, 타깃은 재학습·구성요소 고정 등 조건을 바꾼 실험에서 주의력이 구조를 반영할 수 있음을 보이므로, 전자의 전제에 대한 후속 검증으로 같은 질문에 대한 보완적 근거를 제공한다.

두 문단은 같은 논쟁 축을 다루지만, 제안된 방향의 ‘supports’로는 충분하지 않습니다. 좌측 문단은 Jain과 Wallace의 ‘attention cannot be used as a means of explanation’라는 결론과, 이에 대한 직접 반박으로서 (1) attention 가중치만 바꾸는 실험은 실제 attention-based model이 아니며 재학습이 필요하다는 점, (2) ‘설명은 하나가 아니라 여러 개일 수 있다’는 점을 요약합니다. 우측 문단은 다국어 BERT에서 attention 패턴으로 의존구문 구조를 복원할 수 있음을 보인다고만 말하며, “if you let it”라는 조건 아래 attention이 구조를 반영할 수 있음을 제시합니다. 따라서 우측은 좌측의 직접 반박을 실험적으로 후속 점검하는 보완적 근거로 볼 여지는 있지만, 좌측의 ‘직접 반박’ 자체를 지지하는 증거는 아니며, ‘주의력 가중치만을 바꾸고 재학습하지 않으면 실제 주의력 기반 모델을 시험한 것이 아니다’라는 프레임과도 정확히 일치하지 않습니다.

## 독립 검토
좌측은 ‘attention cannot be used as a means of explanation’이라는 Jain과 Wallace의 결론과, Wiegreffe와 Pinter가 ‘가중치만 바꾸는 것은 real attention-based model이 아니고 재학습이 필요하다’고 반박한 점을 정확히 담고 있다. 우측도 명시적 통사 주어에서 attention이 구조를 더 잘 복원하고, K/Q와 V를 다르게 고정했을 때 구조 저장 양상이 달라진다는 결과를 제시해 같은 질문의 다른 측면을 보완한다.

## 남은 반론
다만 우측은 설명 가능성 자체를 직접 검증하지 않고 통사 구조 복원에 한정되므로, 좌측의 ‘설명 수단’ 논쟁과 같은 수준의 인과적 결론으로 바로 이어진다고는 볼 수 없다.

[[argument]] · [[escalations]]
