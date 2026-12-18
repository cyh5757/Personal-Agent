---
name: relation-23
description: "판단 유보 · 판단 유보 · 색인 #22 → #20"
---

# 판단 유보 · 판단 유보 · 색인 #22 → #20

비교 대상으로 고른 이유 · 직접 인용

두 문단은 모두 순환 계열 모델의 학습과 성능을 다루지만, 하나는 번역 성능과 긴 문장 처리에 대한 결과이고 다른 하나는 RNN 학습의 기울기 문제와 해결책에 관한 내용이어서 같은 정밀 주장으로 직접 대응되지 않는다. 따라서 후속 연구의 조건이나 한계를 이 문단쌍만으로 특정할 수 없다.

## 논증을 제시한 글 · [[reading-13]]
Sequence to Sequence Learning with Neural Networks

LSTM 기반 순차-순차 모델은 영어-프랑스어 번역에서 WMT’14 전체 테스트셋 BLEU 34.8을 달성했고, 긴 문장에서도 잘 작동했다고 보고한다.

1쪽 · https://arxiv.org/pdf/1409.3215#page=1

## 비교 대상 · [[reading-12]]
On the difficulty of training Recurrent Neural Networks

순환 신경망은 기울기 소실과 폭주 문제를 가지며, 이를 다루기 위해 폭주 기울기에는 gradient norm clipping, 소실 기울기에는 soft constraint를 제안한다.

1쪽 · https://arxiv.org/pdf/1211.5063#page=1

## 독립 검토
두 문단은 모두 순환 신경망 계열의 학습 문제를 다루지만, 첫 문단은 LSTM 기반 seq2seq의 번역 성능과 긴 문장 처리 결과를 보고하고, 둘째 문단은 RNN의 기울기 소실/폭주 문제와 이를 위한 gradient norm clipping 및 soft constraint를 제안한다. 따라서 같은 정밀 주장으로 대응되는 직접 증거가 아니며, 후속 연구의 조건·한계를 이 쌍만으로 특정할 수도 없다.

## 남은 반론
가장 큰 한계는 둘 사이에 동일한 주장 대상이나 동일한 평가 축이 없다 점이다. 첫 문단에는 번역·BLEU·긴 문장, 둘째 문단에는 학습 안정화와 기울기 문제만 있어 ‘트랜스포머의 무순환 번역 성능/병렬성’이나 그 후속 조건을 뒷받침하는 연결 고리가 없다.

[[argument]] · [[escalations]]
