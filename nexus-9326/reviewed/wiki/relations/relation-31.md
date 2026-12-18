---
name: relation-31
description: "판단 유보 · 판단 유보 · 색인 #34 → #22"
---

# 판단 유보 · 판단 유보 · 색인 #34 → #22

비교 대상으로 고른 이유 · 직접 인용

두 문서는 모두 신경망 기반 번역의 성능을 다루지만, 하나는 Transformer 심화 기법의 개선 효과를 말하고 다른 하나는 LSTM seq2seq의 번역 성능과 장문 처리 가능성을 제시하므로, ‘순환 구조 없이 번역 성능과 학습 병렬성’이라는 질문의 핵심 주장과 직접 대응되지 않아 서로의 명제를 정확히 정렬할 근거가 부족하다.

## 논증을 제시한 글 · [[reading-22]]
Depth Growing for Neural Machine Translation

깊은 NMT를 만들기 위한 두 단계 접근이 WMT14 영어→독일어와 영어→프랑스어 번역에서 강한 Transformer 기준선보다 유의미한 개선을 보였다고 말한다.

5558쪽 · https://aclanthology.org/P19-1558.pdf#page=1

## 비교 대상 · [[reading-13]]
Sequence to Sequence Learning with Neural Networks

멀티레이어 LSTM 인코더-디코더가 WMT’14 영어→프랑스어에서 34.8 BLEU를 달성했고, 장문에서 어려움이 없었다고 보고한다.

1쪽 · https://arxiv.org/pdf/1409.3215#page=1

## 독립 검토
제시된 두 단락은 모두 WMT14 번역 성능을 언급하지만, 하나는 더 깊은 NMT를 만드는 두 단계 접근이 강한 Transformer 기준선보다 개선을 보였다고만 말하고, 다른 하나는 멀티레이어 LSTM 인코더-디코더의 BLEU 34.8과 긴 문장에서도 어려움이 없었다고 보고합니다. 전자는 Transformer의 순환 구조 부재나 학습 병렬성의 근거를 직접 제시하지 않고, 후자도 Transformer와의 직접 비교가 아닙니다. 따라서 질문의 핵심 주장과 정확히 정렬되는 관계는 확인되지 않습니다.

## 남은 반론
가장 큰 한계는 두 인용문 사이에 직접 대응되는 주장(순환 구조 없이 병렬성을 확보했다는 근거 vs 후속 연구의 조건·한계)이 없다는 점입니다. 특히 source는 ‘strong Transformer baselines’에 대한 개선만 말하며, target은 LSTM의 성능과 장문 처리 가능성만 말해 서로를 지지하거나 보완한다고 보기 어렵습니다.

[[argument]] · [[escalations]]
