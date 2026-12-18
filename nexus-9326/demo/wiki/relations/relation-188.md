---
name: relation-188
description: "조건 한정 · 검토 동의 · 색인 #11 → #54"
---

# 조건 한정 · 검토 동의 · 색인 #11 → #54

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 설명성, 조건부 검증, 충실성

양쪽 모두 Jain과 Wallace의 문제제기를 직접 언급하지만, 대상 문헌은 이를 비판만 하지 않고 과제별 조건을 나눠 재해석한다. 따라서 'attention이 설명이 될 수 있는가'에 대해 전면 부정이 아니라, text classification에서는 한계를 인정하고 NLI/NMT처럼 attention이 예측에 실질적으로 필요할 때만 해석 가능성을 주장하는 것으로 범위를 제한한다. 직접 반박(refutes)이라기보다 조건부로 한계를 명시하는 관계이다.

## 논증을 제시한 글 · [[reading-10]]
A Primer in BERTology: What We Know About How BERT Works

Jain과 Wallace의 결론은 주로 text classification 실험에 근거하며, 이 범위에서는 attention weight 해석 가능성에 대한 추론이 타당하지 않을 수 있고, NLI와 NMT처럼 uniform attention이 성능을 크게 떨어뜨리는 경우에는 해석 가능성 논의가 더 합리적이다.

5쪽 · https://arxiv.org/pdf/2002.12327#page=5

## 비교 대상 · [[reading-49]]
Attention Interpretability Across NLP Tasks

attention은 다양한 NLP 과제에서 예측에 중요한 경우 해석 가능하며, 특히 attention이 예측에 필수적이지 않으면 해석 가능성 주장은 성립하지 않는다.

1쪽 · https://arxiv.org/pdf/1909.11218#page=1

## 최초 제안과 이견 · 조건 한정
두 문단 모두 attention 해석 가능성을 다루지만, SOURCE는 개별 헤드/시각화의 한계를 지적하고 TARGET는 특정 조건(NLI/NMT와 같이 attention이 예측에 필수적인 경우)에서만 해석 가능하다고 범위를 한정하므로, TARGET의 일반적 주장 범위를 SOURCE가 제한한다고 볼 수 있다.

SOURCE는 주의 시각화가 정성적 분석에 그치며 ‘결정적 증거’로 해석해서는 안 된다고 말하고, 개별 헤드가 전체 그림을 제공하지 못한다고 지적한다. 그러나 TARGET는 다양한 NLP 과제에서 attention 가중치가 해석 가능하고 feature importance와 상관되지만, 예측에 attention이 필수적이고 단순 게이트로 환원될 수 없는 경우에만 그렇다고 제한한다. 두 문단은 attention 해석 가능성이라는 같은 주제를 다루지만, SOURCE가 TARGET의 특정 조건부 결론을 직접 반박하거나 같은 명제를 제한한다고 볼 근거는 부족하다.

## 독립 검토
대상 문헌은 text classification에서는 Jain & Wallace류 결론이 타당하지 않을 수 있지만, NLI/NMT에서는 uniform attention이 성능을 크게 떨어뜨려 attention 해석 논의가 더 합리적이라고 조건을 나눠 제시하므로, 전면 반박보다 범위 제한의 관계가 맞다.

## 남은 반론
다만 이 결론은 특정 실험 설정과 일부 NLP 과제에 한정되며, 모든 NLP 과제에서 attention이 예측의 설명이 된다고 일반화할 근거는 없다.

[[argument]] · [[escalations]]
