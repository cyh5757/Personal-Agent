---
name: reading-13
description: "Attention is not Explanation"
---

# Attention is not Explanation

Sarthak Jain, Byron Wallace (2019) · https://aclanthology.org/N19-1357/

ACL Anthology · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-7]] 반박

## 방법
여러 NLP 과제(SST, IMDB, ADR Tweets, 20 Newsgroups, AG News, MIMIC 두 과제, CNN QA, bAbI, SNLI)에서 BiLSTM 중심의 attention 모델을 학습한 뒤, attention과 gradient/leave-one-out 중요도 사이의 Kendall τ 상관을 계산하고, attention을 무작위로 섞거나 최적화로 adversarial attention 분포를 찾아 출력 변화(TVD)와 분포 차이(JSD)를 비교했다.

## 논지
표준 attention 가중치는 입력의 중요도를 일관되게 반영하지 못하고, 서로 매우 다른 attention 분포도 거의 같은 예측을 낼 수 있으므로, attention heatmap을 모델 출력의 의미 있는 설명으로 취급해서는 안 된다는 결론을 제시한다.

## 근거 · 3543쪽
연구 질문의 핵심은 attention 가중치가 feature importance와 상관하는지, 그리고 대체 attention이 예측을 바꾸는지이며, BiRNN에서는 둘 다 일관되게 성립하지 않는다고 요약한다.

https://aclanthology.org/N19-1357.pdf#page=1

## 근거 · 3551쪽
한계로서 저자는 몇몇 attention 변형만 다뤘고, 다른 사양의 attention은 다른 결론을 낼 수 있으며, seq2seq 번역은 평가하지 않았다고 명시한다.

https://aclanthology.org/N19-1357.pdf#page=9

## 서지와 논증 관계
[[work-w2934842096]]

- [[relation-12]] · 검토 동의 · 반박 ← [[work-w2968210605]]
- [[relation-25]] · 판단 유보 · 문헌 소개 → [[work-w1514535095]]
- [[relation-36]] · 판단 유보 · 판단 유보 → [[work-w2113459411]]
- [[relation-43]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-51]] · 판단 유보 · 판단 유보 → [[work-w2171469118]]
- [[relation-52]] · 검토 동의 · 문헌 소개 ← [[work-w3098267758]]
- [[relation-55]] · 판단 유보 · 판단 유보 ← [[work-w3006881356]]
- [[relation-57]] · 검토 동의 · 보완 ← [[work-w3022265721]]
- [[relation-59]] · 판단 유보 · 판단 유보 ← [[work-w4285175926]]
- [[relation-60]] · 판단 유보 · 판단 유보 ← [[work-w3125508822]]
- [[relation-61]] · 검토 동의 · 문헌 소개 → [[work-w1525961042]]
- [[relation-62]] · 검토 동의 · 문헌 소개 → [[work-w1544827683]]
- [[relation-63]] · 판단 유보 · 판단 유보 → [[work-w1840435438]]
- [[relation-64]] · 판단 유보 · 문헌 소개 ← [[work-w4387355345]]
- [[relation-65]] · 판단 유보 · 판단 유보 ← [[work-w3011574394]]
- [[relation-66]] · 판단 유보 · 반박 ← [[work-w4226082499]]
- [[relation-67]] · 판단 유보 · 반박 ← [[work-w3021385998]]
- [[relation-68]] · 검토 동의 · 조건 한정 ← [[work-w7152006522]]
- [[relation-69]] · 판단 유보 · 판단 유보 ← [[work-w7197046484]]
- [[relation-70]] · 검토 동의 · 지지 ← [[work-w3030406438]]
- [[relation-71]] · 판단 유보 · 판단 유보 → [[work-w2253795368]]
- [[relation-72]] · 판단 유보 · 판단 유보 ← [[work-w4387946951]]
- [[relation-73]] · 검토 동의 · 문헌 소개 ← [[work-w4396648991]]
- [[relation-74]] · 검토 동의 · 문헌 소개 ← [[work-w4312158082]]
- [[relation-168]] · 판단 유보 · 판단 유보 → [[work-w1746111881]]
- [[relation-207]] · 판단 유보 · 판단 유보 ← [[work-w3187418919]]
- [[relation-208]] · 판단 유보 · 판단 유보 → [[work-w2977162702]]
- [[relation-209]] · 판단 유보 · 문헌 소개 ← [[work-w3115320986]]

## 한계
저자도 이 결론이 모든 attention 변형에 일반화된다고 말하지 않으며, RNN/특정 attention 설계와 비구조적 출력 과제에 한정해 평가했다. 또한 gradient나 LOO를 정답 설명으로 보지 않고, adversarial attention이 항상 학습 분포 아래에서 그럴듯하다고 볼 수 있는지는 따로 보장하지 않는다.

[[argument]]
