---
name: relation-214
description: "판단 유보 · 판단 유보 · 색인 #26 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #26 → #20

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 어텐션 시각화, 충실성

두 문서는 모두 attention을 사용하지만, 하나는 설명 가능성과 인간 해석의 적절성을 묻는 XAI 맥락이고 다른 하나는 기계독해 성능 비교 맥락이라 동일한 정확한 주장으로 정렬되지 않는다. 따라서 한쪽이 다른 쪽의 전제를 직접 반박하거나 같은 질문에 대한 조건부 검증을 제공한다고 볼 근거가 부족하다.

## 논증을 제시한 글 · [[reading-24]]
Making AI Understandable for Humans : the Plausibility of Attention-Based Explanations in Natural Language Processing

이 논문은 주의 맵을 이용해 비전문가에게 설명할 수 있는지, 그리고 단일 층·단일 헤드 주의 기제의 경우에 초점을 맞추어 연구 질문을 설정한다.

45쪽 · https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=45

## 비교 대상 · [[reading-18]]
Teaching Machines to Read and Comprehend

이 논문은 주의 기반 읽기 모델을 제안하고, 유니폼 리더와 비교해 어텐티브 리더가 더 높은 정확도를 보인다고 보고한다.

7쪽 · https://arxiv.org/pdf/1506.03340#page=7

## 독립 검토
제시된 두 문서는 동일한 정확한 주장으로 정렬되지 않습니다. 왼쪽은 주의 맵의 ‘비전문가 대상 설명 가능성(plausibility)’과 단일 층·단일 헤드 주의의 연구 질문을 제시하는 반면, 오른쪽은 CNN/Daily Mail 독해 벤치마크에서 Uniform Reader와 Attentive Reader의 정확도를 비교하는 성능 보고입니다. 따라서 한쪽이 다른 쪽의 전제를 직접 반박한다거나, 같은 질문에 대한 조건부 검증을 제공한다고 보기 어렵고, 서로 다른 문제 설정을 다룹니다.

## 남은 반론
오른쪽은 설명 가능성이나 인간 해석의 적절성을 논하지 않고, 단지 읽기 모델의 정확도 결과를 제시합니다. 왼쪽도 ‘단일 층·단일 헤드’와 ‘비전문가에게 설명’이라는 범위로 제한되어 있어, attention 가중치가 일반적으로 예측의 설명이 되는지에 대한 직접 근거가 아닙니다.

[[argument]] · [[escalations]]
