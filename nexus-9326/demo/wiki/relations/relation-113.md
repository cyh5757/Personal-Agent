---
name: relation-113
description: "문헌 소개 · 판단 유보 · 색인 #38 → #32"
---

# 문헌 소개 · 판단 유보 · 색인 #38 → #32

비교 대상으로 고른 이유 · 직접 인용

좌측은 survey가 Jain/Wallace 계열 논의로 언급한 후속 결과로, attention 기반 attribution과 다른 attribution의 불일치를 보고하며 attention 가중치의 해석 가능성에 의문을 제기하는 맥락이다. 우측은 LIME 논문으로, 국소 근사 설명이 예측에 충실하고 신뢰 판단에 쓸 수 있다고 주장한다. 그러나 좌측이 우측의 특정 전제나 결론을 직접 겨냥해 반박하는 내용은 아니고, 서로 다른 설명법과 평가를 다루므로 직접적 지지나 반박으로는 정렬되지 않는다. 따라서 관계는 보고로 제한된다.

## 논증을 제시한 글 · [[reading-36]]
Explainable Information Retrieval: A Survey

후속 조사에서는 attention weight로 얻은 feature attribution이 Integrated Gradients와 음의 상관을 보였고, 모델이 특별 토큰과 마침표 토큰에 과도한 attention을 두지만 이는 문서빈도가 높아서일 수 있다고 해석한다.

9쪽 · https://arxiv.org/pdf/2211.02405#page=9

## 비교 대상 · [[reading-30]]
"Why Should I Trust You?": Explaining the Predictions of Any Classifier

LIME은 예측을 국소적으로 해석 가능한 모형으로 설명하며, 여러 분류기와 데이터에서 충실하고 신뢰 판단에 유용한 설명을 제공한다고 주장한다.

1쪽 · https://arxiv.org/pdf/1602.04938#page=1

## 최초 제안과 이견 · 판단 유보
질문이 요청한 Jain과 Wallace의 ‘attention 가중치가 설명이 될 수 있는가’ 논쟁과 그에 대한 직접 반박, 그리고 조건을 바꾼 후속 검증은 제공된 두 발췌문에 직접 나타나지 않는다. 따라서 이 서베이는 설명 평가의 일반적 한계를 말할 뿐 특정 attention 설명 전제에 대한 명시적 반박이 아니고, LIME 논문은 다른 설명 기법의 정당성을 주장하므로 같은 정확한 쟁점으로 정렬할 근거가 부족하다.

두 발췌문은 같은 쟁점에 직접 정렬되지 않습니다. 서베이 쪽은 post-hoc 설명의 평가에서 정답 설명(ground truth)이 없어 생기는 일반적 ‘chicken-and-egg’ 문제를 말할 뿐, 특정 attention 가중치가 설명이 될 수 있는지에 대한 Jain·Wallace식 주장이나 그 전제에 대한 직접 반박을 제시하지 않습니다. LIME 발췌는 분류 예측을 지역적 해석가능 모델로 설명하는 기법과 그 유용성/충실성 주장을 담지만, attention 설명 논쟁과의 직접 대응이나 조건 변경을 통한 후속 검증은 드러나지 않습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 좌측은 attention weight와 Integrated Gradients의 음의 상관, 특별 토큰에 대한 과도한 attention 및 그 원인에 대한 추측을 보고할 뿐, 우측 LIME의 국소 근사 설명이 충실하고 신뢰 판단에 유용하다는 결론을 직접 겨냥해 반박하지는 않는다.

## 남은 반론
범위 한계: 두 문단 모두 설명 방법의 유용성을 다루지만, 좌측은 attention attribution의 한계와 해석 문제, 우측은 LIME의 fidelity와 trust utility를 다루므로 같은 testable premise를 직접 비교할 근거가 부족하다.

[[argument]] · [[escalations]]
