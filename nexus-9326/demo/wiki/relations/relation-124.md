---
name: relation-124
description: "판단 유보 · 판단 유보 · 색인 #20 → #29"
---

# 판단 유보 · 판단 유보 · 색인 #20 → #29

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 어텐션 시각화, 충실성, 해석가능성

두 문헌은 모두 attention의 유효성을 주장하지만, 하나는 기계 독해의 정답 예측 성능이고 다른 하나는 기계번역의 BLEU 성능으로 질문의 핵심인 'attention 가중치가 모델 예측의 설명이 될 수 있는가'에 대한 직접 비교가 아니다. 따라서 범위가 달라 상호 보완적 배경일 뿐, 같은 정밀 주장으로 정렬하기에는 근거가 부족하다.

## 논증을 제시한 글 · [[reading-18]]
Teaching Machines to Read and Comprehend

이 문서는 CNN/Daily Mail 데이터셋에서 Attention 계열 Reader가 Uniform Reader보다 높은 정확도를 보였다고 보고하며, attention이 독해 성능에 유효할 수 있음을 시사한다.

7쪽 · https://arxiv.org/pdf/1506.03340#page=7

## 비교 대상 · [[reading-27]]
Effective Approaches to Attention-based Neural Machine Translation

이 문서는 전역/지역 attention 두 방식이 WMT 번역 과제에서 효과적이며, 특히 지역 attention이 비-attentional 시스템보다 BLEU를 개선한다고 보고한다.

1412쪽 · https://aclanthology.org/D15-1166.pdf#page=1

## 독립 검토
두 문헌 모두 attention이 과제 성능에 유효하다는 결과를 제시하지만, 한 쪽은 독해(CNN/Daily Mail)에서 Attention Reader가 Uniform Reader보다 정확도가 높다는 보고이고, 다른 쪽은 번역(WMT)에서 global/local attention이 BLEU를 개선한다는 보고입니다. 따라서 동일한 정밀 주장인 ‘attention 가중치가 모델 예측의 설명이 될 수 있는가’에 대한 직접 근거가 아니라, 서로 다른 과제에서의 성능 향상이라는 별개의 주장입니다.

## 남은 반론
제시된 두 발췌문만으로는 attention 가중치의 ‘설명 가능성’ 전제에 대한 직접 검증이나 반박이 전혀 나오지 않습니다. 또한 후속 연구로 연결하려면 Jain과 Wallace, Wiegreffe와 Pinter의 명시적 주장 및 직접 반박 문구가 필요하지만, 여기에는 그런 텍스트가 없습니다.

[[argument]] · [[escalations]]
