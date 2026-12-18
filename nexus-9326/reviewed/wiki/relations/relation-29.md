---
name: relation-29
description: "판단 유보 · 판단 유보 · 색인 #28 → #22"
---

# 판단 유보 · 판단 유보 · 색인 #28 → #22

비교 대상으로 고른 이유 · 직접 인용

두 발췌는 서로 다른 모델과 다른 번역 과제를 다루며, 트랜스포머의 순환 구조 부재가 번역 성능·학습 병렬성에 주는 근거와 후속 연구의 조건·한계를 직접 비교할 근거가 없다. 따라서 관계는 불명확하다.

## 논증을 제시한 글 · [[reading-19]]
Learning Deep Transformer Models for Machine Translation

멀티레이어 self-attention 기반 Transformer가 강한 기계번역 성능을 보인다는 점과, 깊은 모델이 레이어 정규화와 이전 층 정보를 다음 층으로 전달하는 방식으로 더 깊게 만들 수 있다는 점을 주장한다.

1810쪽 · https://aclanthology.org/P19-1176.pdf#page=1

## 비교 대상 · [[reading-13]]
Sequence to Sequence Learning with Neural Networks

LSTM 기반 시퀀스-투-시퀀스 모델은 WMT’14 영어-프랑스 번역에서 34.8 BLEU를 달성했고 긴 문장에서도 성능 저하가 없었으며, SMT 후보 재채점 시 36.5 BLEU까지 개선되었다고 보고한다.

1쪽 · https://arxiv.org/pdf/1409.3215#page=1

## 독립 검토
두 발췌는 모두 기계번역을 다루지만, 하나는 딥 Transformer의 심화 방법과 성능 비교를 말하고 다른 하나는 LSTM 기반 seq2seq의 WMT’14 영어-프랑스 번역 성능을 보고합니다. 따라서 제시된 대응은 서로 다른 모델·과제를 단순 병치한 수준이며, 트랜스포머가 순환 구조 없이 번역 성능과 학습 병렬성을 확보한다는 근거 또는 후속 연구의 조건·한계를 직접 뒷받침하지 못합니다.

## 남은 반론
후속 연구 발췌는 Transformer의 병렬성, 순환 구조 부재, 또는 번역 성능의 원인에 대한 직접적 논의를 포함하지 않습니다. 반대로 대상 발췌는 LSTM 결과만 보고하므로, 두 문헌 사이의 관계는 '불명확' 이상으로 정밀하게 연결할 수 없습니다.

[[argument]] · [[escalations]]
