---
name: relation-5
description: "판단 유보 · 판단 유보 · 색인 #15 → #16"
---

# 판단 유보 · 판단 유보 · 색인 #15 → #16

비교 대상으로 고른 이유 · 직접 인용

인용 목록만 제시되어 있고, 대상 논문(Karim Ahmed 등)의 주장이나 이를 둘러싼 평가·반박·실험 결과가 서술되지 않는다.

## 논증을 제시한 글 · [[reading-3]]
Parallel Attention Mechanisms in Neural Machine Translation

인용 목록만 제시되어 있고, 대상 논문(Karim Ahmed 등)의 주장이나 이를 둘러싼 평가·반박·실험 결과가 서술되지 않는다.

6쪽 · https://arxiv.org/pdf/1810.12427#page=6

## 비교 대상 · [[reading-4]]
Weighted Transformer Network for Machine Translation

게이팅을 쓰는 하드 선택 구조는 제안한 결합 방식보다 성능이 더 나쁘다.

8쪽 · https://arxiv.org/pdf/1711.02132#page=8

## 최초 제안과 이견 · 지지
양쪽 모두 Transformer가 recurrence/convolution 없이 self-attention 중심으로 번역 성능을 내는 점을 전제로 하며, 추가 분기/가중화가 성능과 학습 효율을 개선한다는 좁은 결론이 일치한다. 다만 왼쪽은 parallel attention으로 순차 연산 제거와 학습 시간 단축을, 오른쪽은 weighted branches로 더 빠른 수렴과 BLEU 향상을 제시해 구체적 방법은 다르지만 같은 테스트 가능한 주장(성능·학습 효율 개선)을 뒷받침한다.

두 passage 모두 Transformer가 recurrence와 convolution을 제거하고 self-attention 중심으로 번역 성능을 내며, 후속 연구가 병렬/분기형 attention으로 BLEU와 학습 효율을 개선한다고 직접 말한다.

## 독립 검토
SOURCE는 가중치가 큰 다중 분기 합성보다 희소 게이팅이 더 나쁠 수 있다는 점을 실험했다는 내용이라, TARGET 1의 ‘게이팅 구조가 제안된 결합 방식보다 성능이 크게 떨어졌다’는 약한 주장과 대응합니다. 다만 SOURCE는 자체 실험의 음성 결과를 보고할 뿐, TARGET의 주장에 반박하거나 독립적으로 지지하는 새 증거를 제시하지는 않습니다.

## 남은 반론
가장 강한 반읽기는 SOURCE가 동일한 비교를 직접 수행한 내부 실험 결과를 요약한 것이라는 점이다. 하지만 이는 TARGET의 성능 결론에 대한 독립적 증거가 아니라, 동일 논문 내부에서 다른 설계를 시험한 제한된 조건의 결과일 뿐이며 브리지도 없고 범위도 더 좁다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

인용 목록만 제시되어 있고, 대상 논문(Karim Ahmed 등)의 주장이나 이를 둘러싼 평가·반박·실험 결과가 서술되지 않는다.

가장 강한 반읽기는 SOURCE가 동일한 비교를 직접 수행한 내부 실험 결과를 요약한 것이라는 점이다. 하지만 이는 TARGET의 성능 결론에 대한 독립적 증거가 아니라, 동일 논문 내부에서 다른 설계를 시험한 제한된 조건의 결과일 뿐이며 브리지도 없고 범위도 더 좁다.
