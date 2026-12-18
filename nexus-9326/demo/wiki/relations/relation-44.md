---
name: relation-44
description: "문헌 소개 · 판단 유보 · 색인 #15 → #6"
---

# 문헌 소개 · 판단 유보 · 색인 #15 → #6

비교 대상으로 고른 이유 · 직접 인용

두 문헌은 같은 용어(attention/alignments)를 쓰지만, 하나는 2019년의 설명 가능성 논쟁을 요약한 2차 문헌이고 다른 하나는 2015년 번역 모델 제안이다. 대상 문헌은 attention을 예측 설명이 아니라 정렬 학습 메커니즘으로 제시하고, 정성적으로 직관과의 일치를 언급할 뿐 ‘설명’ 여부를 직접 주장하지 않는다. 따라서 직접 지지·반박 관계로 맞추기 어렵고, 주제상 관련성만 있다.

## 논증을 제시한 글 · [[reading-14]]
Is Attention Explanation? An Introduction to the Debate

정리문은 Jain과 Wallace(2019)를 원점으로 소개하며, 이들이 attention weight와 다른 설명 방법의 상관이 낮고 attention weight를 바꿔도 최종 예측이 거의 변하지 않는다는 관찰을 근거로 attention은 설명 수단이 될 수 없다고 결론냈다고 설명한다. 이어 Wiegreffe와 Pinter(2019)는 두 번째 주장과 ‘attention은 설명이 아니라 유일한 설명은 아니다’라는 배타성 논증에 이의를 제기했다고 적는다.

3890쪽 · https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 비교 대상 · [[reading-6]]
Neural Machine Translation by Jointly Learning to Align and Translate

제공된 대상 문헌은 attention을 번역에서 소스 문장의 관련 부분을 자동으로 soft-search하는 정렬 메커니즘으로 제안하며, 질적 분석에서 학습된 soft-alignments가 직관과 잘 맞는다고 보고한다.

1쪽 · https://arxiv.org/pdf/1409.0473#page=1

## 최초 제안과 이견 · 문헌 소개
좌측은 Wiegreffe와 Pinter의 입장을 보고한 2차 문헌의 서술이고, 우측은 원 논문이 제안한 주의 메커니즘과 정성적 관찰이다. 두 문장은 서로 다른 대상에 대한 설명이어서 직접적인 지지·반박 관계를 둘 수 없으므로, 관계는 불충분하다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 제시된 좌측 문장은 2차 문헌이 Jain과 Wallace(2019)에 대한 Wiegreffe와 Pinter(2019)의 반응을 요약한 것이며, 우측 문장은 Bahdanau et al.(2014)의 주의 메커니즘 제안과 정성적 분석에 관한 원문입니다. 따라서 좌측은 우측의 주장에 대한 직접 반박이 아니라, 서로 다른 논문과 서로 다른 쟁점을 다루는 보고입니다. 인용문상 좌측은 ‘attention-based model이 아니다’라는 점과 ‘exclusive explanation’ 주장에 대한 이의를 말할 뿐, 우측의 ‘소스 문장에서 관련 부분을 자동으로 부드럽게 탐색한다’는 제안이나 ‘정성적 분석이 직관과 잘 맞는다’는 서술에 대해 직접적으로 동의·반박하지 않습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 제공된 2022년 정리문은 Jain과 Wallace(2019)의 주장과 Wiegreffe와 Pinter(2019)의 반박을 설명할 뿐, 두 주장 사이의 직접 지지·반박 관계를 새로 확정하지는 않습니다. 대상 문헌은 attention을 정렬 메커니즘으로 제안하고 직관과의 일치를 보고하지만, 이것만으로 ‘attention 가중치가 예측의 설명이 될 수 있다’는 논제에 대한 보고 관계로 맞추기 어렵습니다.

## 남은 반론
범위의 경계는 ‘정렬이 직관과 맞는다’는 질적 관찰이 ‘예측 설명’의 정당화로까지 읽히는지입니다. 제공된 인용만으로는 이 문헌이 설명 가능성 자체를 주장했는지, 아니면 단지 번역 성능과 alignments를 보고한 것인지 구분이 제한됩니다.

[[argument]] · [[escalations]]
