---
name: relation-67
description: "반박 · 판단 유보 · 색인 #25 → #14"
---

# 반박 · 판단 유보 · 색인 #25 → #14

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 Jain and Wallace의 결론을 정면으로 겨냥해, 그들의 permutation 실험과 달리 diversity/orthogonal LSTM에서는 attention permutation 후 출력이 크게 달라져 meaning이 생긴다고 주장한다. 즉, 동일한 전제(permute해도 출력이 거의 안 변하면 explanation이 약하다)에 대해 조건을 바꾸면 faithful explanation이 가능하다고 직접 반박한다. 다만 이는 표준 attention 전반의 부정을 뒤집는 것이 아니라, vanilla LSTM과는 다른 학습 조건에서만 성립한다는 한계가 있다.

## 논증을 제시한 글 · [[reading-23]]
Towards Transparent and Explainable Attention Models

다양성 제약을 넣은 LSTM에서는 attention 가중치가 무작위 permutation에도 민감해져, prediction에 대한 더 faithful한 설명이 된다고 본다.

4212쪽 · https://aclanthology.org/2020.acl-main.387.pdf#page=7

## 비교 대상 · [[reading-13]]
Attention is not Explanation

standard attention modules do not provide meaningful explanations and should not be treated as though they do.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 최초 제안과 이견 · 반박
출처는 서로 같은 질문을 다루지만, 0번은 고정된 LSTM 기반 인코더 조건에서 주의 분포가 충실한 설명이 되지 않는다는 한계를 실험으로 제시하고 0번의 주장에 대해 직접 반박하지는 않으므로, 명시적 반박 관계가 아니라 같은 문제를 다른 조건에서 재검증한 보완적 근거로 보는 것이 가장 안전하다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 출처 0은 LSTM 기반 인코더에서 주의 분포가 충실한/그럴듯한 설명을 제공하지 못한다고 주장할 뿐, 표준 attention 모듈 일반에 대해 ‘설명으로 취급해서는 안 된다’는 식의 직접 반박을 대상의 명시된 전제에 대해 제시하지는 않습니다. 따라서 제시된 관계는 refutes가 아니라 같은 쟁점을 조건 제한적으로 재검토한 근거에 가깝습니다.

## 독립 검토
왼쪽은 표준 attention 일반론을 반박하는 것이 아니라, diversity/orthogonal LSTM에서 permutation 후 출력 변화가 커져 더 faithful하다고 주장하는 결과라서, 오른쪽의 ‘standard attention modules do not provide meaningful explanations’에 대한 직접 반박으로는 범위가 맞지 않습니다.

## 남은 반론
이 결론은 vanilla LSTM의 무의미성을 보여준 오른쪽 전제의 예외를 제시할 뿐이며, 표준 attention 전반에 대해 동일한 테스트와 조건에서 직접 반증했다는 근거는 없습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

TARGET의 주장은 주목 가중치가 설명이 아니라는 점인데, 이 문단에서는 작성자들이 Jain과 Wallace의 방법을 따라 주목 가중치를 무작위로 섞은 뒤 출력이 달라진다는 자체 실험 결과를 제시하며 TARGET의 비판적 문제의식을 직접 다룬다. 다만 이는 TARGET의 전체 주장을 반박하는 것이 아니라 특정 모델에서의 민감도 결과를 보고하는 수준이다.

가장 강한 반대 해석은 SOURCE가 설명 가능성 자체를 입증한 것이 아니라, 특정 입력에서 답 토큰에 대한 주의가 예측 민감도를 갖는다는 점만 보인다는 것입니다. 따라서 TARGET 0의 ‘주의는 의미 있는 설명이 아니다’라는 व्यापक 결론을 직접 무너뜨리기에는 부족하며, 주의가 출력에 영향을 줄 수 있어도 그것이 곧 설명성을 뜻하지는 않습니다.
