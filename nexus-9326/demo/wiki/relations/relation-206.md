---
name: relation-206
description: "판단 유보 · 판단 유보 · 색인 #12 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #12 → #20

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 어텐션 시각화, 충실성, 해석가능성

두 발췌문은 모두 attention을 다루지만, 한쪽은 Transformer 설명성 문제와 후처리 방법을 제안하고 다른 쪽은 기계 독해 데이터셋과 모델 정확도를 보고하므로 같은 질문에 대한 직접 비교가 불가능하다. 따라서 Jain–Wallace 주장, 이에 대한 직접 반박, 후속 조건부 검증이라는 요청된 관계를 이 두 파일만으로는 특정할 수 없다.

## 논증을 제시한 글 · [[reading-11]]
Quantifying Attention Flow in Transformers

Transformer의 여러 층에서는 토큰 정보가 섞여 들어가므로, 원시 attention 가중치는 설명으로 신뢰하기 어렵고 대신 attention rollout/flow 같은 후처리 방법을 제안한다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 비교 대상 · [[reading-18]]
Teaching Machines to Read and Comprehend

이 문서들은 기계 독해를 위한 대규모 감독 학습 데이터와 attentive reader 계열 모델의 성능을 제시한다.

2쪽 · https://arxiv.org/pdf/1506.03340#page=2

## 독립 검토
두 발췌문은 같은 질문(어텐션의 설명 가능성)이나 같은 주장 관계를 담고 있지 않습니다. 왼쪽 발췌문은 Transformer에서 정보가 토큰 간 섞이므로 raw attention이 설명으로 신뢰하기 어렵고, attention rollout/flow라는 사후적 방법을 제안한다고 말합니다. 오른쪽 발췌문은 기계독해를 위한 대규모 감독 학습 코퍼스 구축 방법을 소개할 뿐, 어텐션 설명성이나 Jain–Wallace/Wiegreffe–Pinter 논의를 직접 다루지 않습니다. 따라서 요청된 직접 반박이나 후속 조건부 검증으로 연결할 근거가 없습니다.

## 남은 반론
가장 큰 한계는 target이 어텐션 설명성 논쟁이 아니라 읽기이해 데이터셋/모델 구축 소개라는 점입니다. 두 문서만으로는 동일한 문제에 대한 비교가 성립하지 않으며, 인용된 문구에 Jain, Wallace, Wiegreffe, Pinter 또는 그들의 전제가 전혀 나타나지 않습니다.

[[argument]] · [[escalations]]
