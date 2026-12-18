---
name: relation-25
description: "판단 유보 · 판단 유보 · 색인 #28 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #28 → #20

비교 대상으로 고른 이유 · 직접 인용

두 문단은 모두 순차적 구조의 학습/표현 문제를 다루지만, 하나는 Transformer의 병렬적 인코딩과 깊이 한계에 관한 경험적 주장이고 다른 하나는 RNN의 시간 지연 연결이 과거 정보를 보존한다는 일반적 설명이어서 같은 정밀한 주장으로 직접 대응되지 않는다.

## 논증을 제시한 글 · [[reading-19]]
Learning Deep Transformer Models for Machine Translation

깊은 Transformer는 인코더 깊이가 30층이어도 빔 크기와 무관하게 한 번만 인코딩하므로 Transformer-Big보다 빠를 수 있으며, 깊이가 20층을 넘으면 pre-norm Transformer보다 더 견고하다.

1817쪽 · https://aclanthology.org/P19-1176.pdf#page=8

## 비교 대상 · [[reading-12]]
On the difficulty of training Recurrent Neural Networks

RNN은 시간 지연 연결을 통해 과거 입력 정보를 유지하여 멀리 떨어진 사건 사이의 시간적 상관을 발견할 수 있다.

1쪽 · https://arxiv.org/pdf/1211.5063#page=1

## 독립 검토
두 문단은 각각 깊은 Transformer의 인코더 깊이, 추론 속도, beam size 비의존성에 관한 결과와 RNN 학습의 기울기 소실/폭주 문제를 다룰 뿐, 동일한 정밀 주장으로 연결되지 않습니다. 특히 대상 문단은 시간 지연 연결이 과거 입력을 유지해 장기 상관을 찾는다는 설명을 포함하지 않으며, 출처 문단도 이를 비판하거나 비교하지 않습니다.

## 남은 반론
질문은 번역 성능과 학습 병렬성의 근거 및 후속 한계에 초점을 두지만, 제시된 target은 RNN의 일반적 장점 설명이고 source는 DLCL/Transformer의 깊이·속도 특성만 말합니다. 따라서 두 excerpt 사이에 직접적 대응이나 같은 질문에 대한 보완적 증거가 성립하지 않아 unresolved입니다.

[[argument]] · [[escalations]]
