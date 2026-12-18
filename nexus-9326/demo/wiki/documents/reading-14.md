---
name: reading-14
description: "Is Attention Explanation? An Introduction to the Debate"
---

# Is Attention Explanation? An Introduction to the Debate

Adrien Bibal, Rémi Cardon, David Alfter, Rodrigo Wilkens, Xiaoou Wang, Thomas François, Patrick Watrin (2022) · https://aclanthology.org/2022.acl-long.269/

ACL Anthology · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-4]] 개연성

## 방법
Jain and Wallace(2019)와 Wiegreffe and Pinter(2019)를 출발점으로, 이후 관련 논문들을 주제별로 묶어 문헌을 비판적으로 비교·종합한 개관 논문이다. 텍스트의 attention 설명 가능성에 대한 주장, 반박, 평가 방법, 인간 평가, 기술적·사용자 참여형 해결책을 정리한다.

## 논지
저자들은 attention이 항상 설명은 아니지만, 작업과 평가 조건에 따라 설명으로 작동할 수도 있다고 정리한다. 특히 Jain and Wallace식 반례는 attention과 다른 설명 방법의 상관이 낮고 가중치 조작에 둔감한 경우를 보여주지만(block 12–15), 이후 연구들은 문법·의존구조 같은 특정 과제에서는 attention이 전반적 설명이 될 수 있고(block 36–39), 또 사용자 주석이나 효과적 attention을 통해 더 믿을 만한 설명으로 만들 수 있다고 주장한다(block 55–59, 66–69).

## 근거 · 3890쪽
Jain and Wallace(2019)는 세 과제에서 attention 가중치와 다른 설명법의 상관이 낮고, attention을 무작위·적대적으로 섞어도 최종 예측이 거의 변하지 않는다고 보고하며, 이 근거로 attention은 설명으로 쓸 수 없다고 결론낸다.

https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 근거 · 3890쪽
Wiegreffe and Pinter(2019)는 첫 번째 관찰은 인정하지만, 가중치만 바꾸고 재학습하지 않은 모델은 실제 attention 기반 모델이 아니라고 반박하며, attention은 유일한 설명이 아니라 여러 가능한 설명 중 하나일 수 있다고 주장한다.

https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 서지와 논증 관계
[[work-w4285175926]]

- [[relation-13]] · 검토 동의 · 문헌 소개 → [[work-w2968210605]]
- [[relation-26]] · 판단 유보 · 지지 → [[work-w1514535095]]
- [[relation-44]] · 판단 유보 · 문헌 소개 → [[work-w2133564696]]
- [[relation-58]] · 판단 유보 · 판단 유보 → [[work-w3022265721]]
- [[relation-59]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-75]] · 검토 동의 · 문헌 소개 → [[work-w3021385998]]
- [[relation-76]] · 판단 유보 · 반박 ← [[work-w7152006522]]
- [[relation-77]] · 판단 유보 · 문헌 소개 ← [[work-w7197046484]]
- [[relation-78]] · 검토 동의 · 문헌 소개 → [[work-w3030406438]]
- [[relation-79]] · 판단 유보 · 문헌 소개 → [[work-w1902237438]]
- [[relation-80]] · 검토 동의 · 문헌 소개 → [[work-w2122710056]]
- [[relation-81]] · 판단 유보 · 판단 유보 → [[work-w2253795368]]
- [[relation-82]] · 판단 유보 · 문헌 소개 → [[work-w2282821441]]
- [[relation-83]] · 판단 유보 · 판단 유보 ← [[work-w4387946951]]
- [[relation-84]] · 검토 동의 · 문헌 소개 ← [[work-w4396648991]]
- [[relation-85]] · 판단 유보 · 문헌 소개 ← [[work-w4403344704]]
- [[relation-86]] · 판단 유보 · 판단 유보 ← [[work-w4386794314]]
- [[relation-87]] · 판단 유보 · 문헌 소개 ← [[work-w4312158082]]
- [[relation-88]] · 판단 유보 · 문헌 소개 ← [[work-w4308504405]]
- [[relation-89]] · 검토 동의 · 문헌 소개 ← [[work-w7160133748]]
- [[relation-90]] · 판단 유보 · 문헌 소개 → [[work-w3092292656]]
- [[relation-91]] · 검토 동의 · 조건 한정 → [[work-w2977162702]]
- [[relation-210]] · 판단 유보 · 보완 → [[work-w3125508822]]
- [[relation-211]] · 판단 유보 · 판단 유보 → [[work-w3115320986]]
- [[relation-212]] · 판단 유보 · 문헌 소개 ← [[work-w3187418919]]

## 한계
한계는 이 논문이 새로운 실험을 직접 수행한 것이 아니라, 2019년 이후의 연구만을 선별해 묶은 서술적 종합이라는 점이다(block 10–11). 또한 저자들도 faithfulness와 plausibility가 구분되어야 하며, 평가 기준과 실험 설정이 논문마다 달라 결론이 쉽게 일반화되지 않는다고 지적한다(block 62–65).

[[argument]]
