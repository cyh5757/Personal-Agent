---
name: reading-20
description: "Shallow-to-Deep Training for Neural Machine Translation"
---

# Shallow-to-Deep Training for Neural Machine Translation

Bei Li, Ziyang Wang, Hui Liu, Yufan Jiang, Quan Du, Tong Xiao, Huizhen Wang, Jingbo Zhu (2020) · https://aclanthology.org/2020.emnlp-main.72/

ACL Anthology · [[category-4]] 효율성과 확장성 · [[concept-3]] 트랜스포머 · [[concept-12]] 아키텍처 깊이 · [[concept-10]] 스케일링

## 방법
깊은 Transformer 인코더의 층별 표현 유사도를 분석한 뒤, 얕은 모델의 가중치를 상위 층까지 복사해 점진적으로 더 깊은 모델을 학습하는 shallow-to-deep training을 제안한다. 여기에 블록 단위의 sparse connection과 학습률 재시작을 결합해 48~54층 인코더를 안정적으로 학습한다.

## 논지
층을 더 쌓을수록 NMT 인코더는 더 새로운 표현과 더 전역적인 정보를 학습하며, 인접 층은 비슷하게 동작한다. 이 성질을 이용하면 처음부터 깊은 모델을 학습하지 않아도 얕은 모델에서 시작해 더 깊은 Transformer를 더 빠르게 학습할 수 있다.

## 근거 · 997쪽
층이 깊어질수록 입력 임베딩과의 유사도는 감소하고, 깊은 인코더는 더 새로운 표현을 학습한다는 해석을 제시한다.

https://aclanthology.org/2020.emnlp-main.72.pdf#page=3

## 근거 · 1003쪽
얕은 모델에서 시작해 복사 초기화와 sparse 블록 연결, 학습률 재시작을 쓰는 방식으로 48층 RPR 모델을 성공적으로 학습했고, WMT En-De와 En-Fr에서 약 40%의 학습 속도 향상을 얻었다.

https://aclanthology.org/2020.emnlp-main.72.pdf#page=9

## 서지와 논증 관계
[[work-w3102816807]]

- [[relation-19]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-30]] · 판단 유보 · 지지 → [[work-w2130942839]]
- [[relation-35]] · 판단 유보 · 지지 → [[work-w2133564696]]
- [[relation-40]] · 판단 유보 · 판단 유보 → [[work-w2963542740]]
- [[relation-42]] · 판단 유보 · 관점 차이 → [[work-w2964093309]]
- [[relation-59]] · 판단 유보 · 판단 유보 → [[work-w3066373881]]
- [[relation-60]] · 판단 유보 · 판단 유보 ← [[work-w3177828909]]

## 한계
매우 깊어질수록 성능 이득이 점차 줄고 과적합 징후가 나타난다. 또 블록 연결 밀도와 스택 간격을 어떻게 잡는지에 따라 속도와 번역 품질이 달라져, 최적 설정에 트레이드오프가 있다.

[[argument]]
