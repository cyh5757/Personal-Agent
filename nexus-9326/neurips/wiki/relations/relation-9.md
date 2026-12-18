---
name: relation-9
description: "지지 · 검토 동의 · 색인 #15 → #1"
---

# 지지 · 검토 동의 · 색인 #15 → #1

비교 대상으로 고른 이유 · 직접 인용

좌우 모두 같은 핵심 명제, 즉 순환/합성곱 없이 attention만으로 번역 성능과 학습 병렬성을 확보한다는 결론을 제시한다. 오른쪽은 이를 모델 설계와 실험 결과로 직접 주장하고, 왼쪽은 그 동일한 Transformer를 수정한 뒤에도 같은 방향의 효과를 보고하므로, 좁게는 ‘attention-only Transformer가 병렬성과 학습 효율을 높이고 번역 품질을 개선한다’는 점에서 지지 관계다. 다만 왼쪽은 후속 변형 결과이므로 원 논문의 전제 전체를 그대로 재현한다고 보긴 어렵다.

## 논증을 제시한 글 · [[reading-10]]
Parallel Attention Mechanisms in Neural Machine Translation

순환과 합성곱을 전면 배제한 attention 기반 Transformer가 더 병렬화 가능하고 학습 시간이 크게 짧으며, 번역 품질이 우수하다는 주장이다.

1쪽 · https://arxiv.org/pdf/1810.12427#page=1

## 비교 대상 · [[reading-1]]
Attention Is All You Need

Transformer는 recurrence와 convolution 없이 attention만으로 구성되며, 두 기계번역 과제에서 더 병렬화 가능하고 학습 시간이 훨씬 적게 들면서 성능도 더 좋다.

제공 PDF 1쪽 · https://arxiv.org/abs/1706.03762

## 최초 제안과 이견 · 조건 한정
후속 연구는 원래 Transformer의 '순차 연산 제거'라는 방향을 이어가지만, 자기들 모델에서 병렬 스택 수를 늘리면 학습 시간이 단축되면서도 훈련 시간은 GPU 하나에서 약간 더 길어질 수 있다고 밝혀, '더 병렬화 가능하고 더 빠르다'는 일반화된 주장에 조건을 붙인다.

근거 관계는 ‘qualifies’가 아니라 사실상 후속 연구의 수정·확장에 가깝지만, 제시된 본문만으로는 원 논문의 일반적 주장에 조건을 붙이는 형태로 직접 연결하기 어렵습니다. 원 논문은 순환/합성곱을 배제한 어텐션 기반 구조가 두 번역 과제에서 더 우수하고 더 병렬화 가능하며 학습 시간이 크게 줄었다고 말합니다. 후속 연구는 Transformer를 ‘수정’하여 순차 어텐션 모듈을 병렬로 바꾸면 학습 시간이 줄고 BLEU가 향상된다고 보고할 뿐, 원 논문의 성능·병렬성 주장을 어떤 조건 하에서만 성립한다고 제한하거나 반박하지 않습니다.

## 독립 검토
왼쪽은 Transformer를 병렬 attention으로 바꿔 sequential operations를 줄이고 training time을 낮추며 BLEU를 개선했다고 직접 말하고, 오른쪽은 Transformer가 recurrence와 convolution 없이 attention만으로 구성되며 두 번역 과제에서 더 병렬화 가능하고 학습 시간이 적고 성능이 좋다고 명시해 핵심 명제가 일치한다.

## 남은 반론
다만 왼쪽은 기존 Transformer의 일부 모듈을 병렬화한 변형 결과이므로, 원 논문의 ‘recurrence와 convolution을 완전히 배제한 단일 구조’ 자체를 그대로 검증한 것으로 일반화하는 데는 한계가 있다.

[[argument]] · [[escalations]]
