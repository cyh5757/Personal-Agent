---
name: relation-42
description: "지지 · 판단 유보 · 색인 #12 → #6"
---

# 지지 · 판단 유보 · 색인 #12 → #6

비교 대상으로 고른 이유 · 직접 인용

왼쪽은 attention weight를 설명으로 바로 쓰기 어렵다고 보고, 그 보완책으로 입력 token 수준의 정보를 추정하는 후처리 방법을 제안한다. 오른쪽은 attention이 target 예측에 관련된 source 부분을 자동으로 찾는다는 동일한 종류의 가정에 서 있으며, soft-alignment가 의미 있는 해석을 준다고 말한다. 다만 왼쪽은 깊은 Transformer에서의 token 혼합 문제를 다루고, 오른쪽은 seq2seq 정렬 모델의 초기 제안이라 직접적 동일 결론이라기보다 attention의 해석 가능성을 뒷받침하는 범위의 일반적 정합성으로만 연결된다.

## 논증을 제시한 글 · [[reading-11]]
Quantifying Attention Flow in Transformers

Transformer의 self-attention 가중치는 층이 깊어질수록 token 혼합 때문에 입력 token 설명으로 신뢰하기 어렵고, 이를 보완하는 post hoc 방법으로 attention rollout과 attention flow를 제안한다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 비교 대상 · [[reading-6]]
Neural Machine Translation by Jointly Learning to Align and Translate

모델은 source 문장의 각 단어에 대해 정렬 가중치를 학습해 target 단어 예측에 관련된 부분을 자동으로 찾을 수 있으며, 이 soft-alignment는 해석에 유용하다.

1쪽 · https://arxiv.org/pdf/1409.0473#page=1

## 최초 제안과 이견 · 판단 유보
두 문장은 모두 attention이 입력의 관련 부분을 가리키는 역할을 할 수 있음을 다루지만, 하나는 Transformer에서 raw attention의 설명 신뢰성과 대체 후처리 방법에 관한 주장이고 다른 하나는 기계번역에서의 소프트 정렬 제안 및 정성적 관찰이어서 같은 질문에 대한 직접 비교 근거가 부족하다.

두 문장은 같은 일반 주제(어텐션/정렬)를 다루지만, 제시된 근거만으로는 한쪽이 다른 쪽과 동일한 질문에 대한 직접 비교나 조건 변경 검증이라고 볼 수 없습니다. 첫 문장은 Transformer의 raw attention이 설명으로서 신뢰하기 어렵다는 문제 제기와 rollout/flow라는 후처리 방법 제안이며, 둘째 문장은 기계번역에서 소스 문장 일부를 자동으로 찾는 soft-alignments 제안과 정성적 일치 관찰입니다. 따라서 둘 사이의 대응은 ‘같은 질문에 대한 보완적 설명’ 정도도 아니라, 본문만으로는 정합 가능한 직접 관계가 충분하지 않습니다.

## 독립 검토
두 문서는 같은 문제의식(어텐션의 해석)만 공유할 뿐, 왼쪽은 Transformer에서 raw attention이 설명으로 불안정하다고 보고 post hoc 보정법을 제안하는 것이고, 오른쪽은 source- target 정렬이 target 예측에 유용하다는 초기 NMT 주장이라 동일한 세부 명제를 직접 지지하지 않는다.

## 남은 반론
오른쪽 근거는 단일층 soft-alignment의 정렬 유용성에 한정되며, 깊은 Transformer의 token mixing과 설명 신뢰성 문제까지는 다루지 않으므로 이 범위를 넘어선 ‘설명으로서의 attention’ 일반화는 unresolved이다.

[[argument]] · [[escalations]]
