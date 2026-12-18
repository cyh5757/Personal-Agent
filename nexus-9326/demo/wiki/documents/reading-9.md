---
name: reading-9
description: "AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts"
---

# AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts

Taylor K. W. Shin, Yasaman Razeghi, Robert L. Logan, Eric Wallace, Sameer Singh (2020) · https://aclanthology.org/2020.emnlp-main.346/

ACL Anthology · [[category-4]] 검증 방법론 · [[concept-10]] 해석가능성 · [[concept-3]] 충실성 · [[concept-9]] 정당화 · [[concept-7]] 반박

## 방법
사전학습 마스크 언어모델에 대해, 입력에 공통으로 붙는 트리거 토큰을 그래디언트 기반 탐색으로 자동 생성하고, ［MASK］ 예측을 라벨 토큰 집합에 합산해 과제 성능과 지식 보유를 평가했다.

## 논지
수동 프롬프트보다 자동 생성 프롬프트가 더 잘 작동하며, 일부 과제에서는 추가 미세조정 없이도 MLM이 감성분석·자연어추론·사실 회수·관계 추출을 수행할 수 있다. 다만 이 결과는 프롬프트가 모델 지식을 평가하는 하한일 뿐이고, 특정 과제와 데이터 조건에서는 한계가 있다.

## 근거 · 4222쪽
AUTOPROMPT는 그래디언트 기반 탐색으로 트리거 토큰을 자동 생성하고, 이를 통해 MLM이 추가 파라미터나 미세조정 없이도 감성분석과 NLI를 수행하며 때로는 최신 지도학습 모델 수준의 성능을 보인다고 요약한다.

https://aclanthology.org/2020.emnlp-main.346.pdf#page=1

## 근거 · 4230쪽
저자들은 AUTOPROMPT의 한계로 labeled training data 필요성, 해석성 부족, 불균형 데이터에서의 편향, 그리고 greedy discrete search의 취약성을 명시한다.

https://aclanthology.org/2020.emnlp-main.346.pdf#page=9

## 서지와 논증 관계
[[work-w3098267758]]

- [[relation-8]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-52]] · 검토 동의 · 문헌 소개 → [[work-w2934842096]]
- [[relation-53]] · 판단 유보 · 판단 유보 → [[work-w1840435438]]
- [[relation-54]] · 판단 유보 · 판단 유보 ← [[work-w3011574394]]
- [[relation-120]] · 판단 유보 · 판단 유보 → [[work-w1525961042]]
- [[relation-165]] · 판단 유보 · 판단 유보 → [[work-w243674950]]
- [[relation-195]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]

## 한계
저자들은 QQP와 RTE 같은 과제에서는 수동 및 AUTOPROMPT 프롬프트가 우연 수준을 크게 넘지 못했다고 보고하며, 라벨 불균형과 탐욕적 이산 탐색 때문에 성능이 흔들릴 수 있고 프롬프트 해석성도 낮다고 지적한다.

[[argument]]
