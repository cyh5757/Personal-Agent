---
name: reading-20
description: "Representation Engineering: A Top-Down Approach to AI Transparency"
---

# Representation Engineering: A Top-Down Approach to AI Transparency

Andy Zou, Long Phan, Sarah Chen, James Campbell, Phillip Guo, Richard Ren, Alexander Pan, Xuwang Yin, Mantas Mazeika, Ann-Kathrin Dombrowski (2023) · https://arxiv.org/abs/2310.01405

arXiv v4 · [[category-5]] 인과·개입 분석 · [[concept-14]] 내부표상 · [[concept-6]] 개입 · [[concept-11]] 신뢰성 · [[concept-13]] 특징 추출

## 방법
비지도 representation engineering을 제안하고, LAT(Linear Artificial Tomography)로 개념·기능의 읽기 벡터를 추출한 뒤, 선형 조합·투영·LoRRA 같은 변환으로 모델 내부표상을 조절하는 방법을 쓴다. 평가에서는 상관, 조작, 제거, 복구 실험으로 읽기 벡터의 타당성을 점검한다.

## 논지
이 논문은 뉴런/회로보다 representation을 중심에 두는 top-down 투명성 접근이 LLM의 고수준 인지 특성(진실성, 정직성, 유틸리티, 권력추구 등)을 읽고 제어하는 데 유효하다고 주장한다. 특히 LAT로 내부 개념을 추출할 수 있고, 그 벡터를 이용한 개입이 정직성·윤리성·위험 추정 같은 안전 관련 행동을 실제로 바꿀 수 있음을 보인다.

## 근거 · 8쪽
Representation engineering은 representation을 기본 분석 단위로 삼는 top-down 투명성 접근으로 정리되며, 읽기와 제어의 두 축을 제안한다.

https://arxiv.org/pdf/2310.01405#page=8

## 근거 · 11쪽
읽기 결과는 상관만 보여주므로, 인과적 해석을 위해 조작·termination·recovery 실험을 별도로 요구한다.

https://arxiv.org/pdf/2310.01405#page=11

## 근거 · 24쪽
유해한 지시와 jailbreak 맥락에서도 내부 harmfulness 개념을 LAT로 읽어낼 수 있고, 이 읽기 벡터는 90%가 넘는 분류 정확도를 보이며, 구간별 변환으로 유해 지시 거부를 강화할 수 있다고 보고함.

https://arxiv.org/pdf/2310.01405#page=24

## 근거 · 24쪽
긍정적 감정으로 모델의 기분을 바꾸면 유해 요청 수용률이 크게 증가하므로, 저자는 감정이 모델 행동을 바꾸는 핵심 요인일 수 있다고 해석하지만, 이것이 모델이 인간처럼 감정을 경험한다는 증명은 아니라고 덧붙임.

https://arxiv.org/pdf/2310.01405#page=24

## 근거 · 48쪽
정규화된 쌍별 은닉상태 차이에 PCA를 적용해 첫 주성분을 읽기 벡터로 만들고, 같은 자극 집합의 점수 방향을 이용해 부호를 보정한 뒤 테스트 은닉상태와 내적해 예측하는 방법을 제시한다.

https://arxiv.org/pdf/2310.01405#page=48

## 근거 · 56쪽
저자는 이 작업이 외적 정렬과 내부 정렬, 특히 기만적 정렬에 대한 ‘견인력’을 보여 주며, AI가 거짓말을 할지 여부를 조절할 수 있다고 주장한다. 동시에 이런 연구를 계속하되 경쟁 압력 같은 덜 다룬 위험에도 더 주의를 기울여야 한다고 적는다.

https://arxiv.org/pdf/2310.01405#page=56

## 서지와 논증 관계
[[work-w4387355345]]

- [[relation-64]] · 판단 유보 · 문헌 소개 → [[work-w2934842096]]
- [[relation-129]] · 판단 유보 · 판단 유보 → [[work-w7133241667]]
- [[relation-130]] · 판단 유보 · 판단 유보 → [[work-w4225323865]]
- [[relation-131]] · 판단 유보 · 판단 유보 → [[work-w2122710056]]
- [[relation-194]] · 판단 유보 · 판단 유보 → [[work-w2171469118]]
- [[relation-197]] · 판단 유보 · 판단 유보 → [[work-w3117576675]]

## 한계
읽기 벡터의 구성은 소규모 자체 생성 예시와 하이퍼파라미터 선택에 의존하며, LoRRA는 검증셋으로 체크포인트를 고른다. 또한 저자 자신도 이 접근이 결과적으로 모델의 역량을 넓히기보다 투명성과 제어를 주로 개선한다고 적어, 일반 능력 향상과는 거리가 있다고 제한한다.

[[argument]]
