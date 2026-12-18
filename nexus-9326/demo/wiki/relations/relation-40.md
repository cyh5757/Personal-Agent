---
name: relation-40
description: "지지 · 판단 유보 · 색인 #18 → #5"
---

# 지지 · 판단 유보 · 색인 #18 → #5

비교 대상으로 고른 이유 · 직접 인용

좌측은 18개 언어에서 attention으로 dependency tree와 관계를 디코딩할 수 있다고 보고해, attention이 구조 정보를 담을 수 있다는 점을 제시한다. 우측은 attention weight의 정성적 분석이 단어·구 간 대응과 추론 능력을 보여 준다고 주장한다. 둘 다 attention이 예측과 관련된 구조적 정보를 반영할 수 있다는 좁은 명제를 지지하지만, 좌측은 구문 구조 디코딩, 우측은 entailment 추론의 정성 분석으로 질문과 조건이 달라 직접 동일 주장으로는 한정된다.

## 논증을 제시한 글 · [[reading-16]]
Attention Can Reflect Syntactic Structure (If You Let It)

mBERT의 attention 패턴에서 dependency syntax를 디코딩할 수 있고, 단일 head만으로도 baseline보다 높은 정확도로 전체 트리를 복원할 수 있다.

3031쪽 · https://aclanthology.org/2021.eacl-main.264.pdf#page=1

## 비교 대상 · [[reading-5]]
Reasoning about Entailment with Neural Attention

attention weight를 해석하면 entailment 판단에서 단어·구 수준의 reasoning과 의미적 대응 관계를 보여 줄 수 있다.

1쪽 · https://arxiv.org/pdf/1509.06664#page=1

## 최초 제안과 이견 · 지지
두 문헌 모두 attention 관련 내부 신호를 예측 해석에 연결하지만, 1번은 특정 조건에서 값 벡터가 attention보다 더 구조를 잘 담는다고 보아 해석 범위를 제한한다. 따라서 0번의 'attention 가중치로 reasoning을 보여준다'는 주장에 대해 1번은 동일한 질문에 대한 독립적 보강이 아니라, 무엇을 설명 신호로 볼지의 한계를 제시하는 조건부 근거를 제공한다.

두 발췌문만으로는 1번이 0번의 구체적 주장(“attention 가중치의 질적 분석으로 추론 능력을 보여 주며, 예측 해석의 근거가 될 수 있다”)에 대해 직접 반박하거나 같은 질문에 대한 독립적 지지를 제공한다고 볼 수 없습니다. 1번은 의존구조 복원에서 K/Q보다 V가 더 유용했다는 결과를 보고할 뿐, 0번의 엔테일먼트 추론 설명이나 attention 가중치의 설명 가능성 자체를 대상으로 삼지 않습니다. 따라서 제안된 관계는 지원(supports)로 정당화되지 않으며, 범위가 다른 두 문제를 연결한 수준입니다.

## 독립 검토
좌측은 dependency syntax를 attention 패턴에서 복원할 수 있다고 보고하고, 우측은 entailment에서 attention weights의 정성적 분석이 word/phrase 수준 reasoning을 보여 준다고 주장하므로 질문 차원의 유사성은 있으나 같은 좁은 명제의 독립적 지지는 아니다.

## 남은 반론
좌측은 구문 구조 디코딩, 우측은 entailment 해석으로 대상과 조건이 달라, attention 가중치가 ‘모델 예측의 설명’이라는 일반 명제로 바로 연결하는 범위는 이 두 발췌만으로는 넘는다.

[[argument]] · [[escalations]]
