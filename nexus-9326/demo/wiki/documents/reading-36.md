---
name: reading-36
description: "Explainable Information Retrieval: A Survey"
---

# Explainable Information Retrieval: A Survey

Avishek Anand, Lijun Lyu, Maximilian Idahl, Yumeng Wang, Jonas Wallat, Zijian Zhang (2022) · https://arxiv.org/abs/2211.02405

arXiv v1 · [[category-4]] 검증 방법론 · [[concept-1]] attention 가중치 · [[concept-3]] 충실성 · [[concept-8]] 조건부 검증 · [[concept-2]] 설명성

## 방법
설문형 문헌고찰로 ExIR 논문들을 분류·요약하고, attention 기반 해석은 가중치를 시각화하거나 중요도 점수로 쓰되 그 설명력을 검증하는 연구와 논쟁을 함께 정리했다. 특히 white-box 방법에서 attention weight를 특징 중요도로 다루는 사례와, 평가에서 faithfulness나 visualization을 따지는 틀을 제시한다.

## 논지
이 논문은 explainable information retrieval에서 attention 가중치를 설명으로 쓰는 흐름을 포함해 다양한 설명 방법을 체계적으로 분류하고, 설명 평가는 단순 시각화만으로는 부족하며 충실성 검증이 필요하다고 본다. 또한 attention 가중치가 실제 설명인지에 대한 논쟁이 아직 끝나지 않았다고 정리한다.

## 근거 · 2쪽
attention 기반 방법을 feature attribution의 한 갈래로 분류하고, attention weight를 시각화해 입력의 어느 부분에 모델이 주의를 두는지 보여주는 방식으로 설명을 구성한다고 정리한다. 동시에 attention weight가 실제로 설명인지 여부는 계속 논쟁 중이라고 적는다.

https://arxiv.org/pdf/2211.02405#page=2

## 근거 · 9쪽
일부 연구는 MS MARCO에서 special token의 attention이 가장 크고, 이를 제거하면 성능이 떨어진다고 보고하지만, stopwords는 중요해 보여도 제거해도 성능에 큰 영향이 없다고 관찰했다. 또한 같은 논문은 attention 점수와 Integrated Gradients의 귀속값이 음의 상관일 수 있다고 보고해, attention을 곧바로 설명으로 읽기 어렵다는 한계를 드러낸다.

https://arxiv.org/pdf/2211.02405#page=9

## 근거 · 23쪽
ERASER를 소개하며 rationale 기반 해석 평가의 핵심은 인간 주석 rationale과의 대응, 그리고 comprehensiveness와 sufficiency 같은 기능적 점수로 설명의 의미론적 귀속을 재는 것이라고 정리한다.

https://arxiv.org/pdf/2211.02405#page=23

## 근거 · 27쪽
post-hoc 설명은 ground truth가 없어 정확성 검증이 어려우며, 기능적 지표는 대체물일 뿐 최종적으로 설명의 실제 유용성까지 답하지 못한다는 한계를 명시한다.

https://arxiv.org/pdf/2211.02405#page=27

## 서지와 논증 관계
[[work-w4308504405]]

- [[relation-88]] · 판단 유보 · 문헌 소개 → [[work-w4285175926]]
- [[relation-113]] · 판단 유보 · 문헌 소개 → [[work-w2282821441]]
- [[relation-159]] · 판단 유보 · 판단 유보 → [[work-w3115320986]]
- [[relation-160]] · 판단 유보 · 판단 유보 → [[work-w3006881356]]
- [[relation-161]] · 판단 유보 · 문헌 소개 → [[work-w2977162702]]

## 한계
지식 원천 텍스트에는 attention 가중치 자체를 설명으로 옹호하거나 반박하는 1차 실험 결과가 아니라, 관련 논쟁과 평가 한계를 정리한 개요만 있다. 따라서 Jain-Wallace류 주장에 대한 직접 실험 검증은 이 입력 범위에서 확인되지 않는다(152, 163).

[[argument]]
