---
name: reading-15
description: "Transformers in Time Series: A Survey"
---

# Transformers in Time Series: A Survey

Qingsong Wen, Tian Zhou, Chaoli Zhang, Weiqi Chen, Ziqing Ma, Junchi Yan, Liang Sun (2023) · https://arxiv.org/abs/2202.07125

arXiv v5 · [[category-6]] 비교·한계 · [[concept-1]] 어텐션 · [[concept-3]] 트랜스포머 · [[concept-4]] 장기 의존성 · [[concept-9]] 위치 인코딩

## 방법
시간 시계열용 Transformer 연구를 네트워크 수정과 응용 과제로 나눠 체계적으로 검토하고, 추가로 robustness·모델 크기·seasonal-trend decomposition에 대한 실험적 비교를 수행한 서베이다.

## 논지
Transformer는 순환 없이도 자기어텐션과 위치 인코딩으로 장기 의존성과 상호작용을 포착해 시계열에서 유망하며, forecasting·anomaly detection·classification에 폭넓게 적용된다. 저자들은 이를 첫 포괄적 정리라고 주장하면서 다양한 변형의 강점과 한계를 함께 제시한다.

## 근거 · 1쪽
저자들은 시계열 Transformer를 네트워크 구조와 응용 분야의 두 관점으로 체계적으로 검토하며, 각 방법의 강점과 한계를 함께 정리하고 미래 방향까지 제안한다고 밝힌다.

https://arxiv.org/pdf/2202.07125#page=1

## 근거 · 6쪽
실험에서 단순 seasonal-trend decomposition을 넣으면 여러 Transformer의 MSE가 50~80% 개선되어, 분해 구조가 시계열 예측 성능에 매우 중요하다고 보고한다.

https://arxiv.org/pdf/2202.07125#page=6

## 서지와 논증 관계
[[work-w4385763767]]

- [[relation-50]] · 판단 유보 · 판단 유보 → [[work-w3171649327]]
- [[relation-51]] · 판단 유보 · 판단 유보 → [[work-w2767989436]]
- [[relation-64]] · 판단 유보 · 판단 유보 → [[work-w1793121960]]

## 한계
저자들 스스로도 긴 입력에서 여러 Transformer가 성능이 급격히 떨어지고, 깊이를 늘려도 3~6층이 더 나은 경우가 많아 과도한 확장성이 보장되지 않는다고 지적한다. 또한 decomposition이 성능을 크게 높이지만, 이를 설명하는 더 정교한 설계는 아직 필요하다고 본다.

[[argument]]
