---
name: relation-95
description: "판단 유보 · 판단 유보 · 색인 #25 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #25 → #20

비교 대상으로 고른 이유 · 직접 인용

두 발췌는 모두 attention 기반 모델을 다루지만, 한쪽은 attention의 설명 가능성 기준과 한계, 다른 쪽은 reading comprehension 데이터셋과 모델 설계가 핵심이다. 목표 주장에 대한 직접 대응 문장이 없어 같은 테스트 가능한 전제에서의 지지, 반박, 보완 관계를 특정할 수 없다. 따라서 indexed citation만으로는 관계를 안전하게 정합할 수 없어 unresolved가 가장 적절하다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

이 인용문은 attention 분포가 설명력이 있거나 없다는 기준을 제시하고, LSTM 기반 attention이 faithfulness와 plausibility를 모두 제공하지 못한다고 주장한다. 또한 hidden state 다양성을 높이면 더 faithful한 설명이 가능하다고 제안한다.

4206쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=1

## 비교 대상 · [[reading-18]]
Teaching Machines to Read and Comprehend

이 인용문은 large-scale supervised reading comprehension을 위한 attention 기반 모델을 소개하고, 질문-문맥 정답 예측에 attention을 활용하는 방법을 제시한다.

2쪽 · https://arxiv.org/pdf/1506.03340#page=2

## 최초 제안과 이견 · 판단 유보
왼쪽은 어텐션이 설명이 될 수 있는 조건과 LSTM 기반 모델에서는 그렇지 않다는 범위를 제시하고, 오른쪽은 읽기 이해 작업에서 어텐티브 리더가 성능 우위를 보였다는 결과만 담아 설명성 주장과 직접 대응되지 않는다. 따라서 같은 질문에 대한 보조적 근거로도 정확히 정렬되지 않아, 이 발췌만으로는 Jains류의 주장이나 그 직접 반박·조건 변경 검증과의 관계를 특정할 수 없다.

제시된 두 발췌는 같은 질문(어텐션의 설명 가능성)을 직접 비교하지 않습니다. 왼쪽은 LSTM 기반 인코더에서 높은 attention이 예측에 큰 영향을 뜻하는 충실한 설명이 될 수 없다고 주장하며, 오른쪽은 CNN/Daily Mail 기반 읽기 이해 데이터셋 구축과 그 사용을 소개할 뿐 Attentive Reader의 정확도 우위나 attention의 유효한 주의 메커니즘을 주장하지 않습니다. 따라서 보조적 근거 관계로도 정확히 정렬되지 않으며, 직접 반박·조건 변경 검증으로 볼 근거가 없습니다.

## 독립 검토
두 발췌는 모두 attention을 다루지만, 한쪽은 설명가능성 기준과 한계, 다른 쪽은 supervised reading comprehension 데이터셋과 모델 소개로 시험 가능한 동일 전제를 직접 다루지 않는다. 따라서 같은 주장에 대한 지지·반박 관계를 특정할 근거가 없다.

## 남은 반론
경계: 첫 발췌의 ‘faithful/plausible explanation’ 주장과 둘째 발췌의 ‘attention based deep neural networks’ 소개는 같은 질문에 대한 다른 층위라서, attention 가중치의 설명력이라는 좁은 전제에서 직접 연결되는 문장이 없다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

대상 논문(Karl Moritz Hermann et al.)의 구체적 주장이나 방법을 인용·평가하는 문장이 아니라, 현재 논문 저자들이 bAbI와 CNN 데이터셋을 사용했다고만 서술합니다. 대상의 입장, 방법, 결과에 대한 직접적인 언급이 없습니다.

가장 강한 재해석은 SOURCE가 단지 같은 데이터셋의 사용을 소개할 뿐이고, TARGET의 정확도 결과는 별도의 실험 결과라는 점이다. 따라서 인과적·실증적 뒷받침으로 보기 어렵다.
