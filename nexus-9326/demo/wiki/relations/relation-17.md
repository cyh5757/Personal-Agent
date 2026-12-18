---
name: relation-17
description: "반박 · 판단 유보 · 색인 #26 → #1"
---

# 반박 · 판단 유보 · 색인 #26 → #1

비교 대상으로 고른 이유 · 직접 인용

SOURCE 0은 대상 논문의 이름을 직접 언급하며, ‘많은 가정’을 문제 삼고 ‘prior work does not disprove the usefulness of attention mechanisms for explainability’라고 명시적으로 이의제기한다. 따라서 대상 논문의 핵심 추론에 대한 직접 반박이므로 refutes가 가장 적절하다. 다만 이는 설명 가능성 전반을 무조건 옹호하는 것이 아니라, RNN 모델에서 제안한 대체 검정 하에서 기존 반증이 충분하지 않다는 범위로 한정된다.

## 논증을 제시한 글 · [[reading-24]]
Making AI Understandable for Humans : the Plausibility of Attention-Based Explanations in Natural Language Processing

후속 연구는 Jain과 Wallace의 ‘Attention is not Explanation’ 주장에 대해, 그 결론이 설명의 정의와 모델 전체 요소를 어떻게 다루는지에 의존한다고 보며, 대체 검정들을 제시해 기존 결과가 attention의 설명 가능성을 반증하지 못한다고 직접 반박한다.

18쪽 · https://theses.hal.science/tel-04929211v1/file/TheseDEF_Duc_Hau_NGUYEN.pdf#page=18

## 비교 대상 · [[reading-1]]
Attention is not not Explanation

attention은 설명이 아니며, 기존 검정 결과로 attention의 설명 가능성은 부정된다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 최초 제안과 이견 · 판단 유보
왼쪽은 Jain과 Wallace 및 Wiegreffe와 Pinter를 함께 소개하며 attention 설명의 충실성과 그럴듯함에 대한 논쟁이 있다고만 말하고, 오른쪽은 특정 데이터셋·모델에서 대안 설명을 구성할 수 있지만 그 정도와 판별력에는 한계가 있다고 본다. 두 문장은 같은 주제를 다루지만, 왼쪽은 보고 수준의 개괄이고 오른쪽은 연구 결과의 조건부 범위를 제시할 뿐이라 직접적인 지지·반박 관계로는 특정할 수 없다.

왼쪽 발췌는 최근 연구가 attention 설명의 ‘충실성’과 ‘그럴듯함’을 문제 삼았고, Jain and Wallace(2019)와 Wiegreffe and Pinter(2019)가 그 논의에 포함된다고 보고할 뿐입니다. 오른쪽 발췌는 attention이 모델 추론 이유를 설명할 수 있는지에 대한 일반적 문제의식(‘whether or not… be used to explain’)만 제시하며, ‘그럴듯한 반례’의 구성이나 그 범위·강도 제한은 확인되지 않습니다. 따라서 두 발췌 사이에 direct support, refutation, or even a precise complement를 세울 근거가 부족해 unresolved가 맞습니다.

## 독립 검토
SOURCE는 대상 논문(Jain and Wallace, 2019)에 대해 ‘가정들을 문제 삼는다’고 보고할 뿐, 해당 논문의 특정 전제를 직접 반박하는 저자 자신의 명시적 이의제기까지는 확인되지 않습니다. 또한 여기서의 결론은 ‘prior work does not disprove the usefulness of attention mechanisms for explainability’라는 조건부 주장이지, 곧바로 ‘attention은 설명이 아니다’라는 명제를 뒤집는 refutes로는 좁혀 말하기 어렵습니다.

## 남은 반론
범위가 RNN 모델과 제안한 대체 검정에 한정됩니다. 따라서 이 근거만으로 attention 일반이 설명이 될 수 있다는 강한 결론이나, Jain과 Wallace의 전체 논지를 전면 반박했다고 확장하면 안 됩니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

목표 연구를 직접적으로 언급하며, 위그레프와 핀터가 주의(attention)의 설명 가능성을 신뢰성·설득가능성 관점으로 논의한 맥락이다. 여기서 인용된 내용은 그들의 입장 소개로 보이지만, 저자들이 목표 주장의 전제나 방법을 직접 반박하는 문장은 아니다. 또한 이 문단에는 목표에 대한 저자 자신의 독립 실험 결과가 제시되지 않는다.

최강 역독해는 SOURCE가 attention의 설명 가치에 대한 일반적 회의론을 요약한 것에 불과하다는 점이다. 따라서 TARGET 0의 ‘설명으로 볼 수 있는지’라는 방법론적 실험 결론을 겨냥했다고 보기 어렵고, 단지 관련 논쟁의 배경을 제시한 수준으로 한정된다.
