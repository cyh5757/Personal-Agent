---
name: relation-98
description: "관점 차이 · 검토 동의 · 색인 #26 → #25"
---

# 관점 차이 · 검토 동의 · 색인 #26 → #25

비교 대상으로 고른 이유 · 직접 인용

출처 101은 attention이 내부 정보 흐름을 반영할 수 있다는 관련 견해를 보고하면서도, 사람용 설명의 개연성 개선을 별도로 논한다. 대상 0은 LSTM 기반 인코더에서 attention이 충실성·개연성 모두를 제공하지 못한다고 단정하므로, 같은 대상(attention의 설명 가능성)에 대한 상이한 전제를 제시하는 대비 관계다.

## 논증을 제시한 글 · [[reading-24]]
Making AI Understandable for Humans : the Plausibility of Attention-Based Explanations in Natural Language Processing

주의 가중치가 입력 중요도를 반영해 모델의 내부 정보 흐름을 설명할 수 있다는 견해와, 반대로 attention map의 충실성보다 설명의 개연성을 높이는 쪽에 초점을 두는 논의가 소개된다.

44쪽 · https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=44

## 비교 대상 · [[reading-23]]
Towards Transparent and Explainable Attention Models

이 연구는 LSTM 인코더에서 attention 분포가 모델 예측에 대한 충실한 설명도, 사람에게 이해 가능한 설명도 될 수 없다고 주장한다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 독립 검토
출처 101은 attention이 모델의 내부 정보 흐름을 반영할 수 있다는 견해를 소개하면서도, 충실성(faithfulness)과 개연성(plausibility)을 서로 다른 과제로 구분해 논한다. 대상 0은 LSTM 기반 인코더에서 attention 분포가 예측에 대해 ‘충실한’ 설명도 ‘개연성 있는’ 설명도 될 수 없다고 명시한다. 따라서 둘은 같은 주제(attention의 설명 가능성)를 두고, 한쪽은 내부 흐름/개연성 논의를 소개하고 다른 한쪽은 LSTM 조건에서 두 기준 모두 불충분하다고 주장하는 대비 관계로 읽을 수 있다.

## 남은 반론
다만 101은 특정 연구의 직접적 반박이 아니라 관련 견해를 개괄하는 수준이며, 0의 주장은 LSTM 기반 인코더라는 조건에 한정된다. 또한 101은 ‘사람에게 이해 가능한 설명’의 개연성 문제를 다루지만, 0이 그 개연성까지 실제로 반증하는 범위는 초록만으로는 세부적으로 좁혀진다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

본문에서 Duc Hau Nguyen이 대상 연구와 대비되는 입장을 소개한다. 즉, 대상의 주제인 attention model 설명의 투명성/가시성 문제를 언급하면서, 모델 구조를 바꾸지 않고 attention map의 개연성을 높이는 방법을 옹호한다고 서술한다. 그러나 저자 자신이 대상의 전제나 방법을 직접 반박하는 식의 비판은 보이지 않으며, 독립 실험 결과도 제시하지 않는다.

가장 강한 역독은 SOURCE가 일반적 방법론 제안일 뿐 TARGET 0의 ‘현재 attention은 불충실/비개연적’이라는 판정을 직접 겨냥하지 않는다는 점이다. 실제로 SOURCE는 다른 기법의 개선 가능성을 주장할 뿐, LSTM attention의 본질적 한계나 random permutation 관련 논증을 다루지 않는다.
