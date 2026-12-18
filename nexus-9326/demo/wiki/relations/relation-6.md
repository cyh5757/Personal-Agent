---
name: relation-6
description: "판단 유보 · 판단 유보 · 색인 #1 → #7"
---

# 판단 유보 · 판단 유보 · 색인 #1 → #7

비교 대상으로 고른 이유 · 직접 인용

좌측은 attention이 설명인지에 대한 Jain and Wallace의 전제를 직접 문제 삼는 위계획문이지만, 우측은 전혀 다른 ADR 추출 과제에서 cluster feature의 효과를 보고할 뿐 attention 설명 가능성에 관한 동일한 테스트, 주장, 또는 반박이 없다. 따라서 직접 반박, 지지, 또는 조건을 바꾼 후속 검증으로 정렬할 수 없고, 주제적 연관만 있어 비교 범위를 넘지 못한다.

## 논증을 제시한 글 · [[reading-1]]
Attention is not not Explanation

해당 논문은 ‘Attention is not Explanation’이라는 기존 주장에 대해, 설명 가능성의 정의와 모델 전체 요소를 함께 고려해야 한다고 문제 삼으며, 네 가지 대안적 검사를 제안한다. 또한 일관된 adversarial attention 분포를 찾을 수 있어도 diagnostic MLP에서 성능이 좋지 않아, 선행연구가 attention의 설명 가능성을 완전히 반증하지는 못한다고 본다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 비교 대상 · [[reading-7]]
Pharmacovigilance from social media: mining adverse drug reaction mentions using sequence labeling with word embedding cluster features

제시된 대상 논문은 ADR 추출에서 여러 강한 baseline보다 높은 F-measure 0.82를 달성했고, word cluster feature가 성능 향상에 유의미하게 기여한다고 보고한다.

본문 4문단 · https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

## 최초 제안과 이견 · 판단 유보
두 문서는 모두 기계학습 모델의 해석 가능성/성능을 다루지만, 하나는 어텐션이 설명인지에 대한 논쟁이고 다른 하나는 ADR 추출 성능과 오류 원인 분석이어서 같은 질문에 대한 직접 비교나 인과적 연결이 제시되지 않는다.

제시된 두 문서는 같은 질문에 대한 직접 비교가 아닙니다. 왼쪽 문서는 어텐션이 예측의 설명이 될 수 있는지에 대한 개념적·실험적 논쟁을 다루고 있고, 오른쪽 문서는 ADR 추출에서의 성능 결과와 특징 효과를 보고할 뿐입니다. 따라서 ‘Jain과 Wallace의 주장, Wiegreffe와 Pinter의 직접 반박, 후속 연구가 조건을 바꿔 검증한 근거’라는 문제틀과 오른쪽 문서를 연결할 수 있는 직접적 근거가 없습니다.

## 독립 검토
좌측은 attention이 설명이 될 수 있는지에 대한 기존 주장(Jain and Wallace, 2019)을 직접 문제 삼아 대안적 검사를 제안하고, 우측은 ADR 추출 성능과 word cluster feature의 기여만 보고하므로 같은 테스트나 동일한 설명 가능성 쟁점을 다루지 않는다.

## 남은 반론
우측의 F-measure·feature 효과는 ADR 추출 과제의 성능 결과일 뿐이어서, attention 설명성에 대한 조건 변경 검증이나 직접 반박으로까지 확장하는 경계는 넘지 못한다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

이 인용문은 대상 논문의 주장이나 방법을 다루지 않고, 단지 데이터셋을 포함하지 않았다는 이유를 설명한다. 발화자는 Sarah Wiegreffe와 Yuval Pinter이며, 언급된 것은 Twitter ADR 데이터셋의 사용 제외이다. 대상 저자들의 입장에 대한 식별 가능한 서술이나 반박, 독립 결과는 없다.

가장 강한 연결은 ‘감성 특징을 쓰면 오차가 줄 것이다’라는 일반 아이디어일 뿐인데, SOURCE는 그 아이디어를 평가하지 않고 데이터셋 제외 사유만 말합니다. 따라서 대상 명제의 전제나 결론을 직접 다루지 않는 것으로 봐야 합니다.
