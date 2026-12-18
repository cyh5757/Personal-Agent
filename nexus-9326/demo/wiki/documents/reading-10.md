---
name: reading-10
description: "A Primer in BERTology: What We Know About How BERT Works"
---

# A Primer in BERTology: What We Know About How BERT Works

Anna Rogers, Olga Kovaleva, Anna Rumshisky (2020) · https://arxiv.org/abs/2002.12327

arXiv v3 · [[category-1]] 모델 해석가능성 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-8]] 조건부 검증

## 방법
BERT의 성능·표상에 관한 150편 이상 연구를 정리한 서베이로, MLM 기반 프로빙, attention 가중치 분석, 구조적 프로빙, pruning/압축 연구를 묶어 검토한다. 본 입력에서는 특히 self-attention 해석 가능성에 대해, 여러 연구의 결과를 비교해 어떤 조건에서 설명으로 볼 수 있는지와 한계를 정리한다.

## 논지
저자는 attention 가중치가 일부 경우 유용한 단서가 될 수는 있지만, 단일 헤드의 패턴만으로 예측의 전 과정을 설명한다고 보기는 어렵다고 본다. 특히 많은 연구가 주의 가중치를 해석 수단으로 썼지만, 모델의 실제 추론은 special token 의존, 여러 헤드의 중복, 비선형 변환 때문에 더 복합적이라고 정리한다.

## 근거 · 5쪽
다수의 attention 해석 논문이 있으나, 개별 head의 패턴은 전체 그림이 아니고 정성적 시각화만으로는 최종 증거가 될 수 없다고 정리한다. 저자는 attention weight의 의미가 현재 논쟁 중이며, 선형이 아닌 층이 뒤따르는 다층 모델에서는 개별 head의 패턴만으로는 충분하지 않다고 본다.

https://arxiv.org/pdf/2002.12327#page=5

## 근거 · 12쪽
head와 layer 제거 연구는 특정 정보가 특정 head/layer에 들어 있다고 가정하는데, 저자는 정보가 네트워크 전체에 분산될 수 있으므로 이런 제거가 가중치 공유를 해치고 결론을 왜곡할 수 있다고 지적한다.

https://arxiv.org/pdf/2002.12327#page=12

## 근거 · 15쪽
참고문헌 항목들만 이어지며, 본문의 분석이나 결론은 제시되지 않는다.

https://arxiv.org/pdf/2002.12327#page=15

## 근거 · 23쪽
이 범위는 다양한 BERT 해석·압축·프리트레이닝 관련 선행연구의 인용으로만 구성된다.

https://arxiv.org/pdf/2002.12327#page=23

## 서지와 논증 관계
[[work-w3006881356]]

- [[relation-9]] · 검토 동의 · 문헌 소개 → [[work-w2968210605]]
- [[relation-55]] · 판단 유보 · 판단 유보 → [[work-w2934842096]]
- [[relation-56]] · 판단 유보 · 문헌 소개 ← [[work-w3011574394]]
- [[relation-152]] · 판단 유보 · 판단 유보 ← [[work-w4396648991]]
- [[relation-160]] · 판단 유보 · 판단 유보 ← [[work-w4308504405]]
- [[relation-184]] · 판단 유보 · 판단 유보 ← [[work-w3115320986]]
- [[relation-188]] · 검토 동의 · 조건 한정 → [[work-w2977162702]]
- [[relation-219]] · 판단 유보 · 판단 유보 ← [[work-w3187418919]]

## 한계
서지 목록만 있어 실제 방법·결과·한계를 이 구간에서 판별할 수 없다.

[[argument]]
