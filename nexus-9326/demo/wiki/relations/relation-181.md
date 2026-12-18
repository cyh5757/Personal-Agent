---
name: relation-181
description: "판단 유보 · 판단 유보 · 색인 #12 → #49"
---

# 판단 유보 · 판단 유보 · 색인 #12 → #49

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성, 해석가능성

두 글 모두 attention을 설명으로 바로 동일시하지 말라는 점과, 입력 토큰의 중요도/관련성을 보려는 목적이 핵심이라는 점은 공유한다. 다만 좌측은 Transformer 내부의 정보 흐름을 attention weight로 어떻게 근사할지에 초점을 두고 rollout/flow가 raw attention보다 상관이 높다고 보고하며, 우측은 그런 목적 자체에 대해 saliency가 더 낫다고 주장한다. 따라서 같은 테스트 가능한 전제(‘attention을 설명으로 쓸 수 있는가’)에 대해 직접 지지나 반박이 아니라, 서로 다른 비교 축을 다루는 보완적 논의에 가깝다. 제공된 발췌만으로는 한쪽이 다른 쪽의 특정 주장에 직접 반박하거나 조건을 바꿔 검증한 관계를 확정할 수 없다.

## 논증을 제시한 글 · [[reading-11]]
Quantifying Attention Flow in Transformers

주의집중 가중치는 입력 토큰의 중요도나 모델 예측에 대한 설명으로 곧바로 쓰기 어렵고, 대신 attention rollout/flow처럼 후처리로 정보 흐름을 더 잘 근사하는 방법을 제안한다.

4190쪽 · https://aclanthology.org/2020.acl-main.385.pdf#page=1

## 비교 대상 · [[reading-44]]
The elephant in the interpretability room: Why use attention as explanation when we have saliency methods?

주의집중이 예측 설명인지 여부는 최근 논쟁거리지만, 설명의 목표가 ‘예측에 대한 각 입력 토큰의 책임/관련성’이라면 saliency 방법이 더 적합하고 attention을 쓸 뚜렷한 이유가 없다고 본다.

149쪽 · https://aclanthology.org/2020.blackboxnlp-1.14.pdf#page=1

## 최초 제안과 이견 · 조건 한정
두 글은 모두 attention을 예측 설명으로 쓰는 문제를 다루지만, 대상 글은 특정 설명 목적(모델 개발자가 입력 토큰의 관련성을 알고자 할 때)과 그 관점에서 attention보다 saliency가 낫다고 주장하는 반면, 출처 글은 Transformer 인코더의 raw attention이 혼합 때문에 신뢰하기 어렵다고 조건을 붙여 말해 범위가 더 좁다. 따라서 출처는 ‘attention은 항상 설명이 될 수 없다’는 직접 반박이라기보다, 특정 구조와 분석 단위에서 원시 attention의 한계를 제시해 대상의 일반적 주장 범위를 제한한다.

두 출처는 모두 attention을 설명으로 쓰는 문제를 다루지만, 좌측 글은 Transformer에서 정보가 토큰 간 섞이므로 raw attention이 ‘설명용 프로브로 신뢰하기 어렵다’고 말하며, 롤아웃/플로우를 통해 input token relevance를 근사한 뒤 중요도 점수와 상관을 비교합니다. 우측 글은 설명의 목적이 ‘입력 토큰의 중요도를 찾는 것’이고 사용자 관점이 모델 개발자일 때 saliency가 더 적합하며 attention을 쓸 설득력 있는 이유가 없다고 주장합니다. 따라서 좌측은 우측의 특정 목적·사용자 전제에 대한 직접 반박이라기보다, raw attention의 한계를 Transformer 구조와 정보 혼합이라는 조건 아래에서 제시하는 보완적 근거입니다.

## 독립 검토
두 발췌는 모두 attention을 설명으로 곧바로 동일시하지 말자는 점은 공유하지만, 앞 문헌은 ‘attention weights are unreliable as explanations probes’와 정보 흐름 근사(rollout/flow) 문제를 다루고, 뒤 문헌은 책임/관련성 설명의 목적에는 saliency가 더 적합하다고 주장해 직접 반박 관계로 읽을 수 없습니다.

## 남은 반론
후속 연구가 Jain and Wallace의 특정 전제나 실험적 추론을 직접 겨냥해 반박했는지는 이 두 발췌만으로 확인되지 않으며, 상·하위 layer의 token identifiability 문제라는 조건이 달라 같은 전제를 검증했다고 볼 수 없습니다.

[[argument]] · [[escalations]]
