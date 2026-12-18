---
name: relation-221
description: "판단 유보 · 판단 유보 · 색인 #34 → #18"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #18

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 충실성

문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

attention 가중치는 단독 설명으로는 불충분할 수 있지만, 특정 조건에서는 모델의 구조적/기여 신호를 부분적으로 담을 수 있다

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-16]]
Attention Can Reflect Syntactic Structure (If You Let It)

attention 패턴은 조건에 따라 의존구문 구조를 실제로 반영할 수 있으며, 특히 적절한 학습 목표를 주면 더 구조적으로 정렬된다

3031쪽 · https://aclanthology.org/2021.eacl-main.264.pdf#page=1

## 최초 제안과 이견 · 지지
둘 다 attention이 항상 무의미한 잡음이라는 주장보다, 특정 조건에서는 실제 구조를 포착하는 유효한 신호가 될 수 있다는 점을 보여준다. 전자는 설명성 논쟁 속에서 attention 단독 해석의 한계를 정리하면서도 값벡터·롤아웃 같은 보완적 방법이 입력 기여를 추정할 수 있다고 본다. 후자는 다국어 mBERT의 attention head로 의존구문 트리를 우연 이상으로 복원할 수 있고, 파싱 목적의 fine-tuning 후 성능이 더 좋아져 attention이 구문 구조를 담을 수 있음을 보인다. 다만 둘의 초점은 각각 입력 기여의 해석 방법론과 구문 구조 디코딩이라, 공통 결론은 제한적으로만 성립한다.

좌측은 attention 가중치 단독 설명의 한계를 정리하면서도 값벡터·rollout 같은 대안으로 기여 신호를 추정할 수 있다고 본 반면, 우측은 mBERT의 개별 attention head에서 의존구문 트리를 기준선 이상으로 복원하고 파싱 목표로 미세조정하면 더 구조적으로 정렬된다는 실증 결과를 제시한다. 즉 둘 다 조건부로 attention이 구조적 정보를 담을 수 있다는 점을 직접 뒷받침한다.

## 독립 검토
문헌고찰·개관 논문이 포함되어 있습니다. 기존 결과를 재인용했을 가능성이 있어 독립적인 지지로 세지 않았습니다.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
