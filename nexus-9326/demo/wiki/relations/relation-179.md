---
name: relation-179
description: "문헌 소개 · 판단 유보 · 색인 #34 → #49"
---

# 문헌 소개 · 판단 유보 · 색인 #34 → #49

비교 대상으로 고른 이유 · 공통 개념 · attention 가중치, 충실성

양쪽 모두 attention을 설명으로 보는 논쟁을 다루지만, 제시된 발췌만으로는 왼쪽이 오른쪽의 특정 전제나 결론에 직접 반박하거나 지지한다고 볼 근거가 없다. 왼쪽은 survey로서 관련 문헌을 묘사할 뿐이고, 오른쪽은 position paper로 saliency 우위를 주장한다. 따라서 관계는 상호 인용된 논쟁의 배경을 보고하는 수준에 그친다.

## 논증을 제시한 글 · [[reading-32]]
A Primer on the Inner Workings of Transformer-based Language Models

주의(attention) 가중치가 모델 예측에 대한 설명으로 쓰이는 흐름이 있으며, 이에 대해 혼재된 증거가 존재한다고 요약한다. 또 초기 핵심 연구들은 attention 가중치가 각 입력 토큰의 책임을 충실히 나타내는지에 관심이 있었다고 적는다.

7쪽 · https://arxiv.org/pdf/2405.00208#page=7

## 비교 대상 · [[reading-44]]
The elephant in the interpretability room: Why use attention as explanation when we have saliency methods?

attention을 예측 설명으로 쓰는 최근 흐름이 있지만, 설명의 목표가 입력 토큰의 관련성 파악이라면 saliency 방법이 더 적합하고 attention을 쓸 강한 이유는 없다고 주장한다.

149쪽 · https://aclanthology.org/2020.blackboxnlp-1.14.pdf#page=1

## 최초 제안과 이견 · 문헌 소개
source는 target의 입장을 독립적으로 평가하지 않고 관련 선행연구로 언급할 뿐이므로, target의 주장을 보고하는 관계가 가장 구체적이다. 이 범위는 attention 설명의 대안과 후속 해석 방법을 소개하는 수준에 한정되며, 직접 반박이나 검증을 제시하지 않는다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 제시된 source는 attention 가중치의 대안적 설명 방법과 attention rollout을 소개하는 종합 서술일 뿐, 특정 문헌의 입장을 직접 보고하거나 그 전제를 반박하지 않습니다. 따라서 target의 “attention 설명에 회의적이며 saliency가 더 적합하다”는 주장도, source가 그 주장을 재진술하고 있다는 근거도 부족합니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 왼쪽은 attention 가중치의 설명성에 대한 혼재된 증거와 대안적 입력 attribution 방법을 소개할 뿐, 오른쪽의 “saliency가 더 적합하고 attention을 쓸 강한 이유가 없다”는 특정 결론에 대한 직접 동의는 없다.

## 남은 반론
범위가 다릅니다: 왼쪽은 survey 차원의 개관이고, 오른쪽은 설명의 목표가 입력 관련성일 때의 규범적 판단이므로 같은 시험 가능한 전제에 대한 동일 결론으로 연결하기 어렵다.

[[argument]] · [[escalations]]
