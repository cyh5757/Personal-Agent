---
name: relation-185
description: "판단 유보 · 판단 유보 · 색인 #52 → #53"
---

# 판단 유보 · 판단 유보 · 색인 #52 → #53

비교 대상으로 고른 이유 · 공통 개념 · 개입, 인과성, 충실성

두 문서는 모두 설명의 충실도와 인과 효력을 평가하지만, 하나는 attention baseline과의 성능 비교를 보고하고 다른 하나는 뉴런 설명의 평가 프레임워크를 제시해 낮은 F1과 인과 효력 부족을 보였다고 말하므로, 같은 주장인지 직접 대응시키기엔 대상과 단위가 달라 구체적 일치 근거가 부족하다.

## 논증을 제시한 글 · [[reading-47]]
Causally Grounded Mechanistic Interpretability for LLMs with Faithful Natural-Language Explanations

이 문서는 주의 가중치 대신 회로 수준의 중요 헤드를 찾아 자연어 설명의 충실도를 평가하는 방법을 제안하며, attention baseline보다 F1이 높고 sufficiency가 높다고 보고한다.

1쪽 · https://arxiv.org/pdf/2603.09988#page=1

## 비교 대상 · [[reading-48]]
Rigorously Assessing Natural Language Explanations of Neurons

이 문서는 자연어 설명을 두 모드로 평가해, 가장 자신 있는 설명조차 오류율이 높고 인과적 효력이 거의 없다고 결론짓는다.

317쪽 · https://aclanthology.org/2023.blackboxnlp-1.24.pdf#page=1

## 독립 검토
두 문서는 모두 자연어 설명의 충실도/인과 효력을 평가하지만, 대상과 주장 단위가 다릅니다. SOURCE는 회로 수준에서 중요 attention head를 식별하고 그 설명의 faithfulness를 ERASER식 지표로 평가하는 파이프라인을 제안한다고만 말하며, attention baseline과의 비교 및 sufficiency 향상을 보고합니다. TARGET는 개별 뉴런이 개념을 표상한다는 자연어 설명을 관찰/개입 두 모드로 검증해, 가장 자신 있는 설명조차 오류율이 높고 인과적 효력이 거의 없다고 결론짓습니다. 따라서 후자의 결론을 전자의 결과로 직접 대응시키기엔 명시적 일치 근거가 없습니다.

## 남은 반론
공통 주제는 있으나 SOURCE는 attention-head/회로 설명, TARGET는 뉴런/개념 설명으로 평가 대상이 다릅니다. 또한 SOURCE는 '높은 F1'과 'sufficiency'를 보고하는 반면 TARGET는 '높은 오류율'과 'little to no causal efficacy'를 말해, 같은 질문에 대한 동일한 결론으로 정합시킬 수 없습니다.

[[argument]] · [[escalations]]
