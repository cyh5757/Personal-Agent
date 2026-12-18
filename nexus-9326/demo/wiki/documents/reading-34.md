---
name: reading-34
description: "Sudden Drops in the Loss: Syntax Acquisition, Phase Transitions, and Simplicity Bias in MLMs"
---

# Sudden Drops in the Loss: Syntax Acquisition, Phase Transitions, and Simplicity Bias in MLMs

Angelica Chen, Shwartz-Ziv, Ravid, Kyunghyun Cho, Matthew L. Leavitt, Naomi Saphra (2024) · https://arxiv.org/abs/2309.07311

arXiv v6 · [[category-5]] 인과·개입 분석 · [[concept-6]] 개입 · [[concept-7]] 반박 · [[concept-5]] 인과성 · [[concept-14]] 내부표상

## 방법
BERTBase 계열 MLM을 학습하면서 SAS를 UAS 기반 프로브로 추적하고, 문법 규칙과 연결된 attention 분포에 정규화를 넣어 SAS를 강화·억제한 뒤 loss, UAS, BLiMP, GLUE와 복잡도 지표를 비교했다. 저자들은 개발 궤적 전체를 보는 방식으로 phase transition 시점을 찾고, 조기 SAS 억제/복원 실험으로 원인성을 점검했다.

## 논지
이 논문은 MLM에서 SAS가 짧은 구간에 급격히 생기며 그 직후 문법적 능력의 획득이 따라온다고 주장한다. 또한 SAS는 복잡한 문법 능력에 필요하고, 초기에는 경쟁 전략을 눌러 성능을 해칠 수 있지만, 아주 초기에만 억제하면 오히려 뒤의 학습과 최종 품질이 좋아질 수 있다고 본다.

## 근거 · 1쪽
초록에서 저자들은 훈련 궤적을 관찰하면 SAS가 생기는 짧은 시점과 그 뒤의 문법 능력 획득을 볼 수 있고, SAS 조작 실험으로 그것이 필요하다는 점을 보였다고 요약한다.

https://arxiv.org/pdf/2309.07311#page=1

## 근거 · 9쪽
논의에서 저자들은 랜덤 시드 전반에 걸쳐 SAS 지표와 MLM/BLiMP 능력 사이에 상관이 없었고, 어텐션이 정보흐름의 완전한 대리변수라는 점과 개입이 다른 얽힌 요인을 건드릴 수 있다는 점을 한계로 제시한다.

https://arxiv.org/pdf/2309.07311#page=9

## 근거 · 22쪽
연속형 대체 지표를 써도 SAS와 BLiMP의 단계 전이가 유지된다고 본다. SAS에서는 정답 토큰에 놓인 attention 값을, BLiMP에서는 정답과 오답 CLS 토큰의 상대 확률을 써서 이산 정확도를 대체했지만, 전이가 여전히 분명하다고 보고한다.

https://arxiv.org/pdf/2309.07311#page=22

## 근거 · 26쪽
대안 전략의 증거로 attention 분포가 제시되지만, 저자는 이 증거가 attention을 중요도 지표로 직접 쓸 수 없다는 점 때문에 약화된다고 스스로 한계를 단다. 따라서 position보다 다른 의미 요인에 의존할 수 있다는 해석은 가능하지만 강한 결론으로 제시되지는 않는다.

https://arxiv.org/pdf/2309.07311#page=26

## 서지와 논증 관계
[[work-w4386794314]]

- [[relation-86]] · 판단 유보 · 판단 유보 → [[work-w4285175926]]
- [[relation-114]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-141]] · 판단 유보 · 판단 유보 → [[work-w3030406438]]
- [[relation-157]] · 판단 유보 · 판단 유보 → [[work-w7133241667]]
- [[relation-158]] · 판단 유보 · 판단 유보 ← [[work-w4387946951]]

## 한계
저자도 BERTBase의 일부 단계 전이는 저장된 체크포인트 간격보다 더 작은 시간 규모에서 일어날 수 있어 정확한 순차성을 판단하기 어렵다고 적고, i.i.d. 검증 손실은 여러 전이를 매끈하게 가릴 수 있다고 한다. 또한 attention 분포 증거는 중요도 지표로 직접 쓸 수 없어서 해석이 약하다고 명시한다.

[[argument]]
