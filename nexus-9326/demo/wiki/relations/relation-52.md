---
name: relation-52
description: "문헌 소개 · 검토 동의 · 색인 #10 → #14"
---

# 문헌 소개 · 검토 동의 · 색인 #10 → #14

비교 대상으로 고른 이유 · 직접 인용

본문은 TARGET의 입장을 직접 설명한다. 저자들은 어텐션 시각화가 기반 지식에 의해 원인적으로 결정되지 않을 수 있어 설명으로 쓰는 데 비판을 받는다고 요약한다.

## 논증을 제시한 글 · [[reading-9]]
AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts

본문은 TARGET의 입장을 직접 설명한다. 저자들은 어텐션 시각화가 기반 지식에 의해 원인적으로 결정되지 않을 수 있어 설명으로 쓰는 데 비판을 받는다고 요약한다.

4222쪽 · https://aclanthology.org/2020.emnlp-main.346.pdf#page=1

## 비교 대상 · [[reading-13]]
Attention is not Explanation

attention 가중치는 예측에 대한 의미 있는 설명으로 볼 수 없다

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 최초 제안과 이견 · 지지
두 문서는 같은 핵심 주장(Attention 가중치가 예측 설명이 아니라는 점)을 같은 범위에서 제시한다. 다만 왼쪽은 후속 정리로 attention 시각화의 한계와 유사한 실패 모드를 일반론적으로 덧붙이고 있어, 직접 반박이라기보다 독립적 근거를 보강하는 관계다.

왼쪽 문서는 주의 시각화에 대해 ‘attention scores may be correlated with, but not caused by’라고 하며, Jain과 Wallace(2019)를 인용해 설명 도구로의 사용에 비판이 제기되었다고 요약한다. 오른쪽 문서는 실제로 attention weights와 model outputs의 관계가 불분명하며, 표준 attention 모듈은 의미 있는 설명을 제공하지 않는다고 주장한다. 따라서 왼쪽은 오른쪽의 핵심 결론을 독립적으로 재진술·요약하는 관계로 볼 수 있다.

## 독립 검토
TARGET 0은 attention weight가 입력/예측의 중요도나 설명으로 받아들여지지만 실제로는 출력과의 관계가 불명확하고, 서로 다른 attention 분포가 같은 예측을 낼 수 있어 설명으로 신뢰하기 어렵다는 주장이다. SOURCE는 probing/attention visualization의 실패와 attention이 원인적 지식이 아니라 상관에 그칠 수 있다는 점을 들어 이 같은 한계를 직접 지지하므로 같은 명제를 겨냥한다.

## 남은 반론
강한 역해석은 SOURCE가 독자적 실험 증거를 제시한 것이 아니라 기존 비판을 요약하며, 더 넓게는 LM 지식 추출의 한 방식으로서 attention visualization의 한계만 말할 뿐 TARGET의 구체적 결론(attention weights가 의미 있는 설명이 아님)을 새로 입증하지는 않는다는 점이다. 다만 SOURCE의 서술은 반박이라기보다 같은 한계 전제를 채택한다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

본문은 TARGET의 입장을 직접 설명한다. 저자들은 어텐션 시각화가 기반 지식에 의해 원인적으로 결정되지 않을 수 있어 설명으로 쓰는 데 비판을 받는다고 요약한다.

강한 역해석은 SOURCE가 독자적 실험 증거를 제시한 것이 아니라 기존 비판을 요약하며, 더 넓게는 LM 지식 추출의 한 방식으로서 attention visualization의 한계만 말할 뿐 TARGET의 구체적 결론(attention weights가 의미 있는 설명이 아님)을 새로 입증하지는 않는다는 점이다. 다만 SOURCE의 서술은 반박이라기보다 같은 한계 전제를 채택한다.
