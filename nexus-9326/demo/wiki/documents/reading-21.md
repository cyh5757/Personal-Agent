---
name: reading-21
description: "Pre-trained models for natural language processing: A survey"
---

# Pre-trained models for natural language processing: A survey

Xipeng Qiu, Tianxiang Sun, Yige Xu, Yunfan Shao, Ning Dai, Xuanjing Huang (2020) · https://arxiv.org/abs/2003.08271

arXiv v4 · [[category-3]] 언어모델 내부구조 · [[concept-10]] 해석가능성 · [[concept-2]] 설명성 · [[concept-14]] 내부표상 · [[concept-13]] 특징 추출

## 방법
이 문서는 NLP용 사전학습 모델을 체계적으로 정리한 서베이로, 언어표상학습과 PTM의 역사·구조·사전학습 과제·전이 방법을 종합 분류한다. 특히 비문맥/문맥 임베딩과 Transformer 계열 인코더를 구분해 설명하고, PTM을 표현 유형·아키텍처·사전학습 과제·확장으로 나눈다(block 1, block 58-65).

## 논지
사전학습 모델은 대규모 비라벨 말뭉치에서 보편적 언어표상을 학습해 다운스트림 성능을 높이며, 최근의 핵심 흐름은 더 깊은 Transformer 기반 구조와 MLM/RTD/SOP 같은 자기지도 과제를 통해 더 강한 문맥표상을 얻고 이를 미세조정으로 전이하는 것이다(block 5, block 32-33).

## 근거 · 1쪽
이 서베이는 PTM을 네 관점으로 분류하고, 사전학습 과제·전이 방법·확장 방향까지 포괄적으로 정리한다고 밝힌다. 또한 미래 연구 방향과 기존 PTM의 한계를 논의하는 것이 목적이라고 적는다.

https://arxiv.org/pdf/2003.08271#page=1

## 근거 · 8쪽
PTM 분류는 표현 유형, 아키텍처, 사전학습 과제 유형, 확장으로 나뉘며, attention 관련 논쟁이 아니라 모델 범주화와 전이 학습 정리가 중심이다.

https://arxiv.org/pdf/2003.08271#page=8

## 근거 · 21쪽
attention을 통한 모델 해석을 많이 시도해 왔지만, 저자는 그 효과가 설명 도구로서 아직 논쟁적이라고 정리한다.

https://arxiv.org/pdf/2003.08271#page=21

## 근거 · 22쪽
저자는 PTM의 해석가능성과 신뢰성이 더 탐구되어야 할 과제라고 결론짓고, 특히 adversarial 공격에 대한 취약성과 방어 필요성을 함께 강조한다.

https://arxiv.org/pdf/2003.08271#page=22

## 서지와 논증 관계
[[work-w3011574394]]

- [[relation-47]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-54]] · 판단 유보 · 판단 유보 → [[work-w3098267758]]
- [[relation-56]] · 판단 유보 · 문헌 소개 → [[work-w3006881356]]
- [[relation-65]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-132]] · 판단 유보 · 판단 유보 ← [[work-w3117576675]]
- [[relation-133]] · 판단 유보 · 판단 유보 ← [[work-w4226082499]]
- [[relation-134]] · 판단 유보 · 판단 유보 → [[work-w3037620288]]

## 한계
서베이 논문이어서 직접 새로운 실험으로 attention이 언제 설명이 되는지 판정하지 않는다. 또한 attention의 설명력에 대해 효과가 논쟁적이라고만 말하고, 조건별로 언제 충분한 설명인지에 대한 정량적 기준은 제시하지 않는다.

[[argument]]
