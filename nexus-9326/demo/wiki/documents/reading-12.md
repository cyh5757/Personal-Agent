---
name: reading-12
description: "Transformer Feed-Forward Layers Are Key-Value Memories"
---

# Transformer Feed-Forward Layers Are Key-Value Memories

Mor Geva, Roei Schuster, Jonathan Berant, Omer Levy (2021) · https://aclanthology.org/2021.emnlp-main.446/

ACL Anthology · [[category-3]] 언어모델 내부구조 · [[concept-13]] 특징 추출 · [[concept-14]] 내부표상 · [[concept-10]] 해석가능성

## 방법
사전학습된 16층 transformer 언어모델에서 feed-forward 층의 각 차원을 키-값 메모리로 보고, 훈련 예시의 상위 트리거 prefix를 수집해 인간이 패턴을 주석하고, value를 출력 어휘 분포로 투영해 키와의 일치도를 측정하며, residual 연결을 통한 층간 예측 정제를 분석함.

## 논지
feed-forward 층은 단순한 비선형 변환이 아니라 입력 패턴을 감지하는 key와 다음 토큰 분포를 담는 value로 이루어진 메모리처럼 작동하며, 특히 상위층에서 key의 패턴과 value의 예측이 더 잘 맞고 최종 출력은 여러 메모리의 조합과 residual 기반 점진적 정제로 형성된다는 주장이다.

## 근거 · 5484쪽
초록에서 feed-forward 층을 key-value memory로 보고, key는 훈련 예시의 텍스트 패턴과, value는 출력 어휘 분포와 연결된다고 요약한다.

https://aclanthology.org/2021.emnlp-main.446.pdf#page=1

## 근거 · 5492쪽
토론에서 value-분포와 key 패턴의 상관이 하위층에서 상위층으로 갈수록 커지지만, 이것이 층의 출력 공간 변환 때문인지 self-attention과의 상호작용 때문인지는 미해결 문제로 남겨 둔다.

https://aclanthology.org/2021.emnlp-main.446.pdf#page=9

## 서지와 논증 관계
[[work-w3117576675]]

- [[relation-11]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-132]] · 판단 유보 · 판단 유보 → [[work-w3011574394]]
- [[relation-196]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]
- [[relation-197]] · 판단 유보 · 판단 유보 ← [[work-w4387355345]]

## 한계
저자들은 value를 출력 embedding에 투영해 분포를 보는 방법이 하위층에서는 같은 embedding 공간 가정이 성립하지 않을 수 있어 상관이 약하게 보일 수 있다고 스스로 한계를 적시한다. 또한 이 결과는 WikiText-103에서 학습한 한 개의 transformer LM에 대한 경험적 분석이며, 다른 모델·과제에 대한 일반화는 후속 검증이 필요하다고 밝힌다.

[[argument]]
