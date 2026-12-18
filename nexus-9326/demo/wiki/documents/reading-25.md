---
name: reading-25
description: "Pinpointing Attention-Causal Communication in Language Models"
---

# Pinpointing Attention-Causal Communication in Language Models

Gabriel Franco, Mark E. Crovella (2025) · https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf

NeurIPS · [[category-5]] 인과·개입 분석 · [[concept-5]] 인과성 · [[concept-6]] 개입 · [[concept-14]] 내부표상 · [[concept-10]] 해석가능성

## 방법
저자들은 attention을 설명하기 위한 counterfactual input patching 대신, 모델을 구조적 인과모형처럼 보고 QK 행렬의 SVD와 ‘relative attention’을 이용해 attention-causal communication을 찾는 절차를 제안한다. 먼저 소프트맥스 attention을 선형적으로 다루기 위해 relative attention을 정의하고, 그 값이 양수인 경우만 다루는 보수적 기준을 둔다. 그런 뒤 residual을 QK의 singular vectors 기저로 분해해 신호 subspace를 고르고, 그 subspace에 속한 upstream component의 기여를 선형 분해해 communication graph와 circuit을 재구성한다［19-26, 41-44］.

## 논지
이 논문의 핵심 주장은 attention이 단순 상관 신호가 아니라, 적절한 조건에서는 low-dimensional subspace에 실린 ‘attention-causal communication’으로 해석될 수 있다는 것이다. 저자들은 여러 모델과 과제에서 sparse attention decomposition이 널리 나타나며, 이 신호를 찾으면 한 번의 forward pass만으로 prompt-specific circuit tracing이 가능하고, 개입 실험에서도 신호를 ablate/boost하면 성능이 실제로 변한다고 보고한다［27-34, 35-37, 47-52］.

## 근거 · 1쪽
저자들은 causal analysis의 출발점으로 모델을 구조적 인과모형처럼 두고, QK 행렬과 relative attention을 사용해 attention에 인과적인 low-dimensional communication을 찾겠다고 제안한다.

https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=1

## 근거 · 10쪽
결론에서 이 방법은 유망하지만 heuristic이고, 표준 attention의 quadratic 복잡도를 피하지 못하며, 더 엄밀한 방법과 MLP 인과성은 앞으로의 과제라고 한계로 적는다.

https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=10

## 근거 · 25쪽
알고리즘은 성공 방향을 구한 뒤 잔차를 분해해 씨앗을 고르고, attention head를 재귀 추적해 업스트림 기여자와 간선을 그래프에 추가하는 방식으로 통신 그래프를 만든다.

https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=25

## 근거 · 23쪽
집계된 그래프에서 1% 미만에 등장하는 노드를 먼저 지우고, 프롬프트별 logit 차이 변화를 바탕으로 평균 개입 영향이 임계값보다 작은 간선을 제거한다.

https://proceedings.neurips.cc/paper_files/paper/2025/file/3486e35eb33b5463e25d00b765edf229-Paper-Conference.pdf#page=23

## 서지와 논증 관계
[[work-w7197046484]]

- [[relation-69]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-77]] · 판단 유보 · 문헌 소개 → [[work-w4285175926]]
- [[relation-137]] · 판단 유보 · 문헌 소개 → [[work-w3037620288]]
- [[relation-138]] · 판단 유보 · 판단 유보 → [[work-w4387946951]]
- [[relation-139]] · 판단 유보 · 판단 유보 → [[work-w3030406438]]
- [[relation-173]] · 판단 유보 · 판단 유보 → [[work-w1988541692]]
- [[relation-176]] · 판단 유보 · 판단 유보 → [[work-w7133241667]]
- [[relation-196]] · 판단 유보 · 판단 유보 → [[work-w3117576675]]
- [[relation-205]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]

## 한계
저자들은 방법의 한계를 별도로 논의한다고 적지만, 실제 실험은 공개 오픈소스 모델과 소수의 과제/모델에 국한된다. 또한 집계 그래프는 1% 미만 노드 제거와 임계값 T, β 같은 경험적 기준에 의존하고, Gemma-2에서는 soft-capping을 선형 근사로 처리해 비선형성을 완전히 다루지는 못한다(131-133, 136-139, 189-190, 196-197).

[[argument]]
