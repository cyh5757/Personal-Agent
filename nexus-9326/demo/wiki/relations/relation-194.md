---
name: relation-194
description: "판단 유보 · 판단 유보 · 색인 #22 → #7"
---

# 판단 유보 · 판단 유보 · 색인 #22 → #7

비교 대상으로 고른 이유 · 공통 개념 · 신뢰성, 특징 추출

왼쪽은 내부표현의 해석 가능성에 대한 일반론으로, 오른쪽은 ADR 추출 성능 향상에 대한 경험적 결과라서 동일한 질문 축으로 직접 정렬되지 않는다. 따라서 attention 가중치가 예측 설명이 될 수 있는지, 그리고 그 전제에 대한 직접 반박·조건부 검증이라는 요청과도 맞물릴 만한 직접 대응 근거가 이 두 발췌문에는 없다.

## 논증을 제시한 글 · [[reading-20]]
Representation Engineering: A Top-Down Approach to AI Transparency

전기활동의 특정 상관관계는 예측 정확도 등으로 독립적으로 평가할 수 있으며, 인과성을 말하려면 조작·제거 같은 더 강한 실험이 필요하다고 설명한다.

11쪽 · https://arxiv.org/pdf/2310.01405#page=11

## 비교 대상 · [[reading-7]]
Pharmacovigilance from social media: mining adverse drug reaction mentions using sequence labeling with word embedding cluster features

ADR 추출에서 단어 클러스터 특징이 성능을 높였다고 보고한다.

본문 4문단 · https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

## 독립 검토
두 발췌문은 같은 질문 축으로 정렬되지 않습니다. 왼쪽은 특정 신경활동과 목표 개념의 상관은 예측 정확도로 평가할 수 있지만, 인과성이나 더 강한 효과를 말하려면 조작·제거 실험이 필요하다고 설명하는 일반론입니다. 오른쪽은 ADR 추출에서 word cluster features가 F-measure와 추출 성능을 높였다는 경험적 결과입니다. 따라서 왼쪽이 오른쪽의 성능 향상 결론을 직접 뒷받침하거나, attention 가중치의 설명 가능성에 대한 직접 반박·조건부 검증으로 연결된다고 볼 근거는 없습니다.

## 남은 반론
왼쪽 발췌문에는 attention 가중치나 예측 설명성에 대한 직접 언급이 없고, 인과성 검증을 위한 실험 범주를 제시할 뿐입니다. 오른쪽은 ADR 추출 성능 향상만 보고하며, 내부 표현이 설명으로 쓸 수 있는지에 대한 방법론적 논쟁과는 주제가 다릅니다. 따라서 양쪽을 동일한 주장으로 묶는 것은 과도합니다.

[[argument]] · [[escalations]]
