---
name: relation-2
description: "반박 · 판단 유보 · 색인 #1 → #3"
---

# 반박 · 판단 유보 · 색인 #1 → #3

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 동일 논문에서 Jain과 Wallace의 결론을 직접 겨냥해, 자신들의 대안 실험이 ‘prior work does not disprove the usefulness of attention mechanisms for explainability’라고 명시한다. 이는 대상 논문의 ‘attention is not explanation’이라는 전제를 직접 부정하는 저자 자신의 반박이므로 refutes가 맞다. 다만 이것은 attention이 항상 설명이 된다는 일반론이 아니라, binary classification LSTM 설정과 제시한 진단에서 기존 반박이 성립하지 않는다는 한정된 주장이다.

## 논증을 제시한 글 · [[reading-1]]
Attention is not not Explanation

기존 작업은 attention 분포를 이용해 예측 근거를 설명할 수 있다는 주장에 대해, 더 일관된 adversarial attention 분포를 구성하더라도 진단 MLP에서 잘 작동하지 않아 이전 논문이 attention의 설명 가능성을 반증하지는 못한다고 본다.

11쪽 · https://aclanthology.org/D19-1002.pdf#page=1

## 비교 대상 · [[reading-3]]
Long Short-Term Memory

attention은 explanation이 아니므로 예측 설명으로 볼 수 없다.

1735쪽 · https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 문서는 모두 모델 내부 메커니즘의 역할을 다루지만, 하나는 attention의 설명 가능성에 대한 논쟁이고 다른 하나는 LSTM의 장기 의존성 학습 능력에 대한 설명이라 직접 비교 가능한 동일 주장으로 정렬되지 않는다. 따라서 후속 연구가 특정 전제를 반박하거나 조건을 바꿔 검증한 관계로는 연결할 근거가 부족하다.

두 인용은 같은 질문 축으로 정렬되지 않습니다. 소스는 attention 가중치가 예측 설명이 될 수 있는지에 대한 논의를 제시할 뿐이고, 대상은 LSTM이 긴 시간 간격 의존성을 학습할 수 있도록 설계되었다는 다른 구조적 주장입니다. 따라서 전자에서 후자에 대한 직접 반박, 조건 변경 검증, 또는 동일한 정확한 명제에 대한 대응 관계를 확인할 근거가 없습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 제시된 왼쪽 논문은 Jain과 Wallace의 ‘Attention is not Explanation’에 대해 대안 테스트를 제안하며 그 결론이 설명가능성을 반증하지 못한다고 비판하지만, 대상 논문은 1997년 LSTM으로 완전히 다른 주제이며 동일한 명명된 전제가 없다. 따라서 refutes로 연결할 직접적인 저자 반박과 대상이 맞지 않는다.

## 남은 반론
경계는 ‘attention 설명 가능성’이라는 일반 주제가 아니라, 실제로 지목된 대상 논문의 구체적 주장과 저자 자신의 직접 반박이 같은 문장 수준으로 존재하는지 여부다. 현재 인용의 right는 그 조건을 충족하지 못한다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

본문은 TARGET 논문의 구체적 주장이나 결과를 직접 서술하지 않고, 실험 설계에서 LSTM 구조를 언급하며 대상으로 삼는다는 맥락만 제시한다. 따라서 TARGET의 입장 서술도, 저자들의 직접 반박도, 독립적 증거 제시도 아니다.

가장 강한 반독해는 SOURCE가 인용한 LSTM을 ‘설명 가능성’의 근거로만 사용하며, 그 설계가 장기 의존성 학습을 가능하게 한다는 TARGET의 성능·메커니즘 주장 자체를 재현하거나 반박하지는 않는다는 점입니다. 연결이 성립하려면 SOURCE가 LSTM의 장기 기억 능력 또는 오차 흐름 보존을 독립적으로 실험/분석해야 합니다.
