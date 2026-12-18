---
name: reading-17
description: "Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks"
---

# Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks

Jason Weston, Antoine Bordes, Sumit Chopra, Alexander M. Rush, Bart van Merriënboer, Armand Joulin, Tomáš Mikolov (2015) · https://arxiv.org/abs/1502.05698

arXiv v10 · [[category-4]] 검증 방법론 · [[concept-8]] 조건부 검증 · [[concept-3]] 충실성 · [[concept-10]] 해석가능성 · [[concept-7]] 반박

## 방법
합성 QA 과제 20개를 만들고, 표준 메모리 네트워크·LSTM·N-gram 분류기·외부 자원 사용 SVM을 같은 기준으로 비교했다. 각 과제는 1000개 훈련/1000개 테스트로 평가했고, 95% 이상을 성공 기준으로 삼았다. 또한 더 적은 예제로 성공하는지와 멀티태스크 학습도 추가 분석했다.

## 논지
저자들은 질문응답 기반의 합성 과제가 텍스트 이해·추론 능력을 분해해 점검하는 기준 시험이 될 수 있다고 주장한다. 특히 여러 지지 사실 연결, 부정, 지시어 해석, 시간 추론, 경로 찾기 같은 능력이 풀리지 않으면 실제 언어 이해도 취약할 가능성이 크다고 본다. 실험 결과 표준 MemNN은 일부 과제에서 실패했고, 저자들이 제안한 확장(적응형 메모리, N-gram, 비선형성)은 여러 실패를 성공으로 바꿨지만 여전히 일부 과제는 못 풀었다.

## 근거 · 1쪽
초록에서 저자들은 읽기 이해형 질문응답을 통해 여러 능력을 가르는 프록시 과제를 제안하고, 메모리 네트워크를 확장해 일부 과제를 풀 수 있음을 보였다고 말한다.

https://arxiv.org/pdf/1502.05698#page=1

## 근거 · 9쪽
토의에서 저자들은 이 과제들이 완전한 언어이해의 전제 조건이지만, 합성 상황과 인위적 언어라는 한계가 있고 실제 데이터의 대체물이 아니라고 명시한다.

https://arxiv.org/pdf/1502.05698#page=9

## 서지와 논증 관계
[[work-w1525961042]]

- [[relation-61]] · 검토 동의 · 문헌 소개 ← [[work-w2934842096]]
- [[relation-92]] · 검토 동의 · 보완 → [[work-w1544827683]]
- [[relation-93]] · 검토 동의 · 보완 ← [[work-w1840435438]]
- [[relation-94]] · 판단 유보 · 문헌 소개 ← [[work-w3021385998]]
- [[relation-120]] · 판단 유보 · 판단 유보 ← [[work-w3098267758]]
- [[relation-121]] · 판단 유보 · 판단 유보 → [[work-w1983870751]]
- [[relation-122]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]

## 한계
합성적이고 단순한 시뮬레이션 세계에 기반하므로 실제 대화·실세계 언어의 복잡성을 그대로 대표하지는 못한다. 저자도 이 과제들이 실제 데이터의 대체물이 아니라 보완재라고 밝히며, 특히 지지 사실을 주는 강한 감독을 사용한 점과 1000개 이하의 약지도 설정에서는 일반적인 비수작업 해법이 없다고 한계를 적는다.

[[argument]]
