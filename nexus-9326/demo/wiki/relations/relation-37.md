---
name: relation-37
description: "판단 유보 · 판단 유보 · 색인 #25 → #4"
---

# 판단 유보 · 판단 유보 · 색인 #25 → #4

비교 대상으로 고른 이유 · 직접 인용

제시된 오른쪽 문헌은 감성 word vector 학습과 분류 성능, 데이터셋 특성에 관한 내용만 담고 있어 attention 설명 가능성이나 관련 전제를 직접 다루지 않는다. 왼쪽 문헌도 attention 해석의 조건과 한계를 논하지만, 현재 선택된 오른쪽 문헌과는 동일한 시험 가능한 명제에서 정렬되지 않는다. 따라서 관계는 특정 주장 수준에서 맞물리지 않아 불명확하다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

이 문헌은 문서 단위 감성 분류용 word vector를 학습하는 모델을 제안하고, 감성·비감성 정보를 함께 활용해 분류 성능을 높인다고 보고한다.

4210쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=5

## 비교 대상 · [[reading-4]]
Learning Word Vectors for Sentiment Analysis

이 문헌은 attention 가중치가 모델 예측의 설명인지 여부를 다루지 않는다.

148쪽 · https://aclanthology.org/P11-1015.pdf#page=7

## 최초 제안과 이견 · 판단 유보
두 문단은 모두 NLP 모델 성능과 설명 가능성을 다루지만, 하나는 attention 설명의 타당성을 평가하는 주장이고 다른 하나는 감성 분류용 단어 벡터 학습 결과에 대한 보고이므로 같은 질문에 대한 직접 비교가 아니며 지지·반박·수정 관계를 특정할 근거가 없다.

두 발췌문은 서로 같은 질문에 대한 직접 비교가 아닙니다. 왼쪽은 LSTM 인코더의 attention 분포가 ‘faithful’도 ‘plausible’도 될 수 없다고 주장하며, 높은 동질성(conicity) 때문에 attention 가중치가 의미를 잃을 수 있다고 봅니다. 오른쪽은 감성 분류용 단어 벡터 모델에서 추가 비지도 데이터를 활용하면 성능이 좋아질 수 있음을 보고할 뿐, attention의 설명 가능성이나 그 전제에 대한 직접 반박을 담고 있지 않습니다. 따라서 지지·반박·수정 관계를 특정할 근거가 없습니다.

## 독립 검토
오른쪽 문헌은 감성 word vector 학습과 분류 성능을 다루며 attention 해석 전제에 대한 직접 발언이 없다. 왼쪽 문헌은 attention 분포의 faithful/plausible 설명 가능성을 논하지만, 제시된 오른쪽 문헌은 그와 같은 시험 가능한 명제를 다루지 않아 동일한 쟁점으로 정렬되지 않는다.

## 남은 반론
경계는 명시적 attention 가중치-설명 논제다. 오른쪽 문헌이 attention의 설명성, 가중치 해석, 또는 그 전제에 대한 직접 언급이 없으므로 이 관계는 support나 refute가 아니라 unresolved에 머문다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

소스는 TARGET 논문의 데이터셋을 인용하는 맥락일 뿐, TARGET 저자들의 입장·주장·반박을 직접 서술하지 않는다. 인접 문맥은 단순히 감성분석용 데이터셋 목록을 제시하며, TARGET에 대한 평가나 논쟁적 진술이 없다.

가장 강한 반읽기는 SOURCE가 IMDb를 단순히 감성분석 데이터로 재사용한다고만 말해 TARGET의 ‘중복 영화-라벨 상관’ 추론을 전혀 뒷받침하지 않는다는 점이다. 따라서 동일 데이터셋 언급만으로는 TARGET의 구체적 경험적 주장에 대한 직접적 대응이 아니다.
