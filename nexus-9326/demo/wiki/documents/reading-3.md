---
name: reading-3
description: "Long Short-Term Memory"
---

# Long Short-Term Memory

Sepp Hochreiter, Jürgen Schmidhuber (1997) · https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf

Stanford · 공개 수업 자료 · [[category-3]] 언어모델 내부구조 · [[concept-14]] 내부표상 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성 · [[concept-8]] 조건부 검증

## 방법
장기 시차 문제를 다루기 위해, 순환오류역전파의 기울기 소실·폭주 문제를 분석한 뒤, 입력 게이트와 출력 게이트를 가진 메모리 셀과 상수 오차 캐러셀(CEC)을 도입한 LSTM을 제안하고 여러 인공 시퀀스 과제에서 비교 실험으로 평가함. 블록 1과 6에서 저자는 긴 시간 지연 학습이 어려운 이유를 오차가 시간에 따라 소실하거나 폭주하기 때문이라고 정리하고, 이를 피하는 새 순환 구조를 제시한다.

## 논지
저자의 핵심 주장은 LSTM이 CEC를 통해 내부 상태의 오차 흐름을 일정하게 유지하여, 1000단계가 넘는 장기 의존성도 학습할 수 있고 기존 순환망보다 훨씬 잘 작동한다는 것이다. 블록 2와 113에서 장기 시차를 연결하고 연속값을 저장·계산하는 과제에서도 성공하며, 블록 75와 89에서는 다른 방법보다 성공률과 학습 속도가 높다고 보고한다.

## 근거 · 1735쪽
저자는 장기 시간 간격에 대한 학습이 오차 역전파의 점점 약해지는 흐름 때문에 매우 느리며, 이를 해결하기 위해 새로운 효율적 기울기 기반 방법 LSTM을 도입한다고 설명한다.

https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=1

## 근거 · 1736쪽
LSTM은 내부 상태를 따라 일정한 오차 흐름을 강제하는 구조로 설계되며, 잡음이 있는 입력에서도 1000단계가 넘는 시간 간격을 학습할 수 있다고 주장한다.

https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=2

## 근거 · 1767쪽
LSTM은 CEC 안에서 상수 오차 역전파를 유지해 매우 긴 시간 지연을 가로지를 수 있고, 잡음·분산표상·연속값도 다룰 수 있다고 정리함.

https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=33

## 근거 · 1768쪽
실제 한계는 아직 실세계 데이터에서 검증이 필요하다는 점이며, 저자들은 시계열 예측·음악 작곡·음성 처리에 적용해 보겠다고 밝힘.

https://web.stanford.edu/class/psych209/Readings/HochreiterSchmidthuber97LSTM.pdf#page=34

## 서지와 논증 관계
[[work-w2064675550]]

- [[relation-2]] · 판단 유보 · 반박 ← [[work-w2968210605]]
- [[relation-20]] · 판단 유보 · 판단 유보 ← [[work-w1514535095]]
- [[relation-32]] · 판단 유보 · 판단 유보 ← [[work-w2118463056]]
- [[relation-33]] · 검토 동의 · 문헌 소개 ← [[work-w2133564696]]
- [[relation-34]] · 판단 유보 · 판단 유보 ← [[work-w3187418919]]
- [[relation-35]] · 판단 유보 · 판단 유보 ← [[work-w3125508822]]
- [[relation-122]] · 판단 유보 · 판단 유보 ← [[work-w1525961042]]
- [[relation-128]] · 판단 유보 · 판단 유보 ← [[work-w1840435438]]
- [[relation-136]] · 판단 유보 · 판단 유보 ← [[work-w4226082499]]
- [[relation-205]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]

## 한계
장기 시간 지연에는 강하지만, 99와 100처럼 미세한 시점 구분이 필요한 경우에는 별도 계수 메커니즘이 필요하다고 밝힘. 또 실제 제한을 확인하려면 실제 데이터에 적용해 보아야 한다고 말함.

[[argument]]
