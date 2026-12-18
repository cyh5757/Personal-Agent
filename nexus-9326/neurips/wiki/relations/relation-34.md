---
name: relation-34
description: "판단 유보 · 판단 유보 · 색인 #28 → #23"
---

# 판단 유보 · 판단 유보 · 색인 #28 → #23

비교 대상으로 고른 이유 · 직접 인용

두 문서는 번역 모델의 병렬성·성능 문제를 다루지만, 하나는 깊은 Transformer의 추론 속도와 레이어 수의 효과를, 다른 하나는 고정 벡터 압축이 긴 문장에서 주는 한계를 다룬다. 공통 주제가 넓게 겹치지만 동일한 정밀 주장으로 직접 대응되지는 않으므로 가장 안전한 관계는 불충분 증거에 따른 unresolved이다.

## 논증을 제시한 글 · [[reading-19]]
Learning Deep Transformer Models for Machine Translation

인코더 독립성과 빔 크기와 무관한 한 번의 인코딩 덕분에 30층 인코더가 Transformer-Big보다 더 빠르다고 보고한다.

1817쪽 · https://aclanthology.org/P19-1176.pdf#page=8

## 비교 대상 · [[reading-14]]
Neural Machine Translation by Jointly Learning to Align and Translate

입력 문장을 고정 길이 벡터에 압축하는 기본 인코더-디코더는 긴 문장에서 성능이 급격히 나빠지므로, 정렬을 함께 학습하는 확장 모델을 도입했다고 설명한다.

1쪽 · https://arxiv.org/pdf/1409.0473#page=1

## 독립 검토
두 문서는 모두 기계번역의 인코더-디코더 계열을 다루지만, 제시된 source_claim은 ‘30층 인코더가 Transformer-Big보다 더 빠르다’는 학습·추론 효율 주장이고, target_claim은 ‘고정 길이 벡터 압축의 한계로 긴 문장에서 기본 인코더-디코더 성능이 급격히 나빠져 정렬을 함께 학습하는 확장 모델을 도입했다’는 구조적 한계와 대응책 설명이다. 후자는 전자의 속도/병렬성 근거를 직접 지지하거나 반박하지 않으며, 전자는 후자의 고정 벡터 압축 한계도 다루지 않는다. 따라서 동일한 정밀 주장으로 정렬되지 않아 unresolved가 타당하다.

## 남은 반론
공통점은 번역 모델이라는 매우 넓은 주제뿐이며, 속도·병렬성(Transformer)과 장문 처리 한계·정렬 학습(encoder-decoder)은 서로 다른 질문이다. 또한 source는 ‘beam size와 무관한 인코딩’과 ‘30층이 더 빠름’을 말할 뿐, target의 ‘고정 길이 벡터 압축’이나 ‘긴 문장 성능 급락’을 뒷받침하지 않는다.

[[argument]] · [[escalations]]
