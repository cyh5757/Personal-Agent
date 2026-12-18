---
name: relation-66
description: "반박 · 판단 유보 · 색인 #24 → #14"
---

# 반박 · 판단 유보 · 색인 #24 → #14

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 retrieval이 직접 시각화·수정 가능한 이웃을 제공해 모델 출력을 더 투명하고 해석 가능하게 만든다고 말한다. 오른쪽은 attention weights가 예측에 대한 의미 있는 설명이 아니라고 결론짓는다. 다만 왼쪽은 attention 자체의 설명력을 논박하지 않고, 해석 가능성의 다른 메커니즘(retrieval)을 제시할 뿐이므로 직접 반박 관계로는 못 맞춘다. 따라서 두 문단의 핵심은 같은 질문(모델 내부 기제의 설명력)이지만, 한쪽은 attention 비설명성을, 다른 쪽은 retrieval의 투명성을 말해 정합된 테스트 가능한 명제를 맞추기 어렵다.

## 논증을 제시한 글 · [[reading-22]]
Improving language models by retrieving from trillions of tokens

이 모델은 retrieval이 출력의 해석 가능성을 높여 더 투명한 결과를 제공한다고 설명한다.

1쪽 · https://arxiv.org/pdf/2112.04426#page=1

## 비교 대상 · [[reading-13]]
Attention is not Explanation

attention weights는 예측의 의미 있는 explanation이 아니며 그렇게 취급해서는 안 된다는 주장이다.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 문장은 모두 주의 가중치를 설명으로 보는 통념을 다루지만, SOURCE는 Retrieval 문맥에서 Jain과 Wallace를 인용해 해석의 어려움을 언급할 뿐 그들의 직접 반박이나 후속 조건 검증을 제시하지 않는다. 따라서 이 인용은 대상의 문제 제기를 보고하는 수준으로만 맞고, 요청한 ‘직접 반박’이나 조건을 바꾼 검증과의 정밀한 대응은 불충분하다.

SOURCE는 해당 논문을 인용하며 주의 가중치의 해석 가능성이 떨어진다고 언급하고, TARGET는 주의 가중치가 예측의 의미 있는 설명이 아니라는 결론을 직접 제시한다. 두 문장은 모두 ‘주의 가중치가 설명이 되는가’라는 동일한 질문에 대해 같은 방향의 핵심 주장(설명으로 보기 어렵다)을 담고 있어, TARGET의 주된 결론을 SOURCE가 보고한다고 볼 수 있다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 왼쪽은 retrieval과 chunked cross-attention이 토큰 예측을 돕는다고만 말할 뿐, attention weights가 설명이 아니란 전제를 직접 다루지 않습니다. 오른쪽은 attention weights가 의미 있는 explanation이 아니며 그렇게 취급해서는 안 된다고 명시하므로, 두 문단 사이의 관계는 직접 반박이 아니라 주제만 비슷한 별개 주장입니다.

## 남은 반론
retrieval의 투명성 주장과 attention 비설명성 주장은 서로 다른 메커니즘에 관한 것으로, 같은 testable premise로 맞물리지 않아 refutes 범위를 넘습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

본문은 검색 기반 언어모델의 해석 가능성과 사실성에 대한 저자들의 주장만 담고 있으며, 대상인 Jain과 Wallace의 입장이나 논문 주장에 대한 언급은 없다.

가장 강한 반읽기는 SOURCE가 retrieval의 ‘이해를 돕는 잠재력’을 말할 뿐, 실제로 예측의 정당한 설명을 제공한다고 입증하지는 않는다는 점이다. 따라서 TARGET 0의 ‘주의 가중치는 설명이 아니다’라는 정밀한 부정명제와는 범주가 다르고, 명시적 실험 근거도 없다.
