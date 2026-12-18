---
name: relation-94
description: "문헌 소개 · 판단 유보 · 색인 #25 → #19"
---

# 문헌 소개 · 판단 유보 · 색인 #25 → #19

비교 대상으로 고른 이유 · 직접 인용

두 발췌문은 모두 모델의 한계를 드러내기 위한 평가 과제를 제안하지만, source는 attention 설명의 faithful/plausible 여부를 다루고 target은 question answering toy task의 필요성과 성능 한계를 다룬다. 직접 대응하는 같은 명제는 아니므로 관계는 넓은 주제 유사성 수준에 그친다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

이 글은 주의 메커니즘이 ‘faithful’한 설명이 되려면 높은 attention weight가 예측에 더 큰 영향을 주어야 한다고 정의하고, 자기들 방법이 기존 attention이 이런 faithful 설명을 주지 못한다고 본다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 비교 대상 · [[reading-17]]
Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks

이 글은 여러 toy task가 추론과 언어이해의 전제(prerequisite)이며, 기존 학습 시스템은 일부 과제를 풀지 못한다고 본다.

1쪽 · https://arxiv.org/pdf/1502.05698#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌은 주제와 주장 대상이 달라 attention 설명 가능성에 관한 직접 비교가 불가능하며, 대상 문헌에는 attention에 대한 입장이나 이를 설명으로 본다는 주장이 없다. 따라서 지문만으로는 같은 질문에 대한 근거 관계를 정렬할 수 없다.

두 문헌은 직접 비교 가능한 동일 쟁점을 다루지 않습니다. SOURCE는 LSTM 기반 attention 분포가 고 conicity 조건에서 무작위 순열에도 의미를 잃어 faithful/plausible 설명이 될 수 없다는 자체 주장이고, TARGET는 질의응답용 toy task를 사실적 추론과 읽기 이해 평가를 위한 기준 작업으로 제안하는 내용입니다. TARGET에 attention 설명 가능성에 대한 입장이나 SOURCE의 전제에 대한 직접 반박이 없으므로, 둘 사이의 관계는 정렬 불가입니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 두 발췌문은 서로 다른 논점이다. 하나는 attention 가중치의 faithful/plausible 설명 가능성을 정의·비판하고, 다른 하나는 question answering toy task를 prerequisite로 제안하며 기존 시스템의 수행 한계를 말한다. 두 문장은 같은 시험 가능한 명제를 직접 다루지 않으므로 근거가 부족하다.

## 남은 반론
인과적·평가적 범위가 다르다. 한쪽은 예측 설명의 타당성, մյուս쪽은 toy task의 필요성과 성능 한계이므로 같은 수준의 명제로 정렬할 수 있는지 추가 근거가 필요하다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

대상 논문은 인용 목록으로만 등장하고, 본문은 QQP와 QA 데이터셋 설명 및 모델 전개에만 집중한다. 대상의 주장이나 방법을 직접 소개하거나 반박하는 문장은 없다.

가장 강한 역해석은 SOURCE가 목표 과제들(예: QA, 분류)을 참고해 실험 설정을 정한 것이므로 간접적으로 같은 문제의식을 공유한다는 점이다. 하지만 공유된 주제만으로는 TARGET의 주장에 대한 명시적 이의제기나 독립적 뒷받침이 되지 않으며, 전제·추론을 건드리지도 않는다.
