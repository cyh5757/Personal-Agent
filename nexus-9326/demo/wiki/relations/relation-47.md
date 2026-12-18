---
name: relation-47
description: "판단 유보 · 판단 유보 · 색인 #23 → #6"
---

# 판단 유보 · 판단 유보 · 색인 #23 → #6

비교 대상으로 고른 이유 · 직접 인용

좌측은 attention 기반 해석가능성 논쟁에 대한 2차 문헌의 요약이고, 우측은 NMT에서 alignment를 학습하는 방법을 제안하는 원 논문이다. 다만 좌측 발췌에는 Jain과 Wallace, Wiegreffe와 Pinter의 구체적 주장이나 직접 반박이 없고, 우측 발췌도 설명성에 대한 명시적 주장만 있으며 예측 설명의 전제에 대한 직접 공방은 보이지 않는다. 따라서 같은 질문 축( attention이 설명이 될 수 있는가 )과는 연결되지만, 요청한 정확한 주장 대응은 불충분하다.

## 논증을 제시한 글 · [[reading-21]]
Pre-trained models for natural language processing: A survey

정리문은 attention 메커니즘이 포함된 PTM의 해석가능성을 다루며, attention이 해석에 유효한지는 여전히 논쟁적이라고만 말한다.

21쪽 · https://arxiv.org/pdf/2003.08271#page=21

## 비교 대상 · [[reading-6]]
Neural Machine Translation by Jointly Learning to Align and Translate

해당 논문은 고정 길이 벡터가 성능 향상의 병목이라고 보고, source sentence의 관련 부분을 soft하게 찾는 alignment를 학습하는 방식으로 이를 확장한다고 제안한다. 또한 정성적 분석에서 soft-alignment가 직관과 잘 맞는다고 본다.

1쪽 · https://arxiv.org/pdf/1409.0473#page=1

## 최초 제안과 이견 · 판단 유보
출처 2는 주의 가중치의 설명력에 대한 일반적 논쟁을 언급할 뿐 특정 논문이나 직접 반박을 지목하지 않고, 대상 0은 주의 기반 정렬을 번역 성능 향상을 위한 구조적 제안으로만 제시하므로 같은 질문에 대한 직접적 주장 대 직접 반박 관계로 정렬할 근거가 부족하다.

불일치합니다. 출처 2는 주의 메커니즘을 이용한 해석 가능성 연구가 ‘여전히 논쟁적’이라고 일반적으로 서술할 뿐, 특정 주장(Jain과 Wallace)이나 그에 대한 Wiegreffe와 Pinter의 직접 반박을 명시하지 않습니다. 대상 0은 주의가 번역 성능을 높이기 위해 고정 길이 벡터 병목을 완화하도록 ‘확장’하자는 구조적 제안으로, 예측 설명으로서의 주의 가중치의 타당성을 둘러싼 논쟁에 대한 직접 입장 표명이 아닙니다. 따라서 제안된 관계는 같은 질문을 공유하지만, 출처가 직접적으로 정렬해 주는 주장-반박 관계로는 뒷받침되지 않아 unresolved가 맞습니다.

## 독립 검토
좌측은 attention 해석가능성의 논쟁성을 요약할 뿐, Jain과 Wallace 또는 Wiegreffe와 Pinter의 직접 주장·반박을 식별해 서술하지 않는다. 우측은 alignment 학습 제안과 정성적 정합성만 제시할 뿐, attention이 예측 설명인지에 대한 직접 공방이나 조건을 바꾼 검증으로 연결되지 않는다.

## 남은 반론
둘 사이를 잇는 범위는 ‘attention/soft-alignment가 해석에 유용할 수 있다’는 일반적 주제 수준에 그친다. 이 발췌만으로는 특정 논문들의 전제에 대한 직접 반박이나 후속 조건부 검증이라는 testable premise까지는 정당화되지 않는다.

[[argument]] · [[escalations]]
