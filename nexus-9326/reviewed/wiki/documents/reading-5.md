---
name: reading-5
description: "Grammar as a Foreign Language"
---

# Grammar as a Foreign Language

Oriol Vinyals, Łukasz Kaiser, Terry Koo, Slav Petrov, Ilya Sutskever, Geoffrey E. Hinton (2015) · https://arxiv.org/abs/1412.7449

arXiv v3 · [[category-6]] 비교·한계 · [[concept-1]] 어텐션 · [[concept-2]] 순환 신경망 · [[concept-6]] 인코더-디코더

## 방법
3층 LSTM 인코더-디코더에 어텐션을 붙인 시퀀스-투-시퀀스 파서를 만들고, 구문 트리를 선형화해 WSJ의 소규모 정답 데이터와 대규모 고신뢰 합성 코퍼스로 학습했다. 평가에는 EVALB F1을 사용했고, 길이별 성능·빔 크기·드롭아웃·사전학습 영향도 따로 점검했다.

## 논지
범용 시퀀스-투-시퀀스와 어텐션만으로도 구문 분석에서 기존 특화 파서를 따라잡거나 능가할 수 있으며, 특히 어텐션은 작은 데이터에서도 데이터 효율을 크게 높여 단일 모델로 새 최고 성능과 높은 처리 속도를 얻을 수 있다.

## 근거 · 1쪽
WSJ의 작은 인간 주석 데이터만으로는 기본 시퀀스-투-시퀀스 LSTM이 성능이 매우 낮았지만, 어텐션을 넣은 모델은 단일 모델 88.3 F1, 앙상블 90.5 F1로 올라가 BerkeleyParser와 맞먹는다고 보고했다.

https://arxiv.org/pdf/1412.7449#page=1

## 근거 · 5쪽
고신뢰 대규모 코퍼스로 학습한 단일 LSTM+A는 92.5 F1을 달성해 이전 최고 기록을 넘었고, 앙상블은 92.8 F1까지 올랐다. 같은 맥락에서 모델이 드문 경우 비정상 트리를 출력해 후처리로 괄호를 보정했다고 밝혔다.

https://arxiv.org/pdf/1412.7449#page=5

## 서지와 논증 관계
[[work-w1869752048]]

- [[relation-4]] · 판단 유보 · 판단 유보 ← [[work-w2626778328]]
- [[relation-12]] · 판단 유보 · 판단 유보 → [[work-w1810943226]]
- [[relation-49]] · 판단 유보 · 판단 유보 → [[work-w2130942839]]
- [[relation-66]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]

## 한계
소규모 데이터만 쓰는 기본 LSTM은 거의 쓸모 있는 성능을 내지 못했고, 어텐션이 없으면 데이터 효율이 크게 떨어진다. 또한 긴 문장에서는 성능 저하가 완전히 사라지지 않으며, 일부 비정상 트리와 문장 경계가 불명확한 예에서 오류가 남는다.

[[argument]]
