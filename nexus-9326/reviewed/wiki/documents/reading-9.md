---
name: reading-9
description: "Llama 2: Open Foundation and Fine-Tuned Chat Models"
---

# Llama 2: Open Foundation and Fine-Tuned Chat Models

Hugo Touvron, Louis Martin, Kevin Stone, Peter Albert, Amjad Almahairi, Yasmine Babaei, Nikolay Bashlykov, Soumya Batra, Prajjwal Bhargava, Shruti Bhosale (2023) · https://arxiv.org/abs/2307.09288

arXiv v2 · [[category-6]] 비교·한계 · [[concept-3]] 트랜스포머 · [[concept-7]] 자기어텐션 · [[concept-8]] 멀티헤드 · [[concept-9]] 위치 인코딩

## 방법
대규모 사전학습 후 지도 미세조정과 RLHF를 결합한 Llama 2 계열을 만들고, 공개 데이터 혼합·GQA·긴 문맥·안전용 데이터와 적대적 평가를 통해 성능과 안전성을 함께 점검했다.

## 논지
저자는 공개 기반의 Llama 2와 Llama 2-Chat이 기존 오픈소스 모델보다 대부분의 벤치마크와 인간 평가에서 더 잘 작동하며, 일부 폐쇄형 모델에 근접할 수 있다고 주장한다. 또한 세부 미세조정·안전 개선 절차를 공개해 재현성과 책임 있는 개발을 돕겠다고 말한다.

## 근거 · 3쪽
Llama 2와 Llama 2-Chat을 최대 70B 규모로 공개하고, 도움됨과 안전성 벤치마크에서 기존 오픈소스보다 대체로 낫고 일부 폐쇄형 모델과 비슷한 수준이라고 본문이 주장한다.

https://arxiv.org/pdf/2307.09288#page=3

## 근거 · 19쪽
인간 평가는 4천 개 정도의 프롬프트에 한정되고 실제 사용 사례를 다 덮지 못하며, 코드·추론 관련 프롬프트도 없어서 다른 설정에서는 결과가 달라질 수 있다고 저자가 한계로 적는다.

https://arxiv.org/pdf/2307.09288#page=19

## 근거 · 24쪽
안전 RLHF 후에는 안전 보상모델 점수가 오른쪽으로 이동하고 위험 응답의 긴 꼬리가 줄어들지만, 도움됨 보상모델 분포는 거의 보존되어 안전 추가가 유의미한 성능 저하를 일으키지 않았다고 관찰한다.

https://arxiv.org/pdf/2307.09288#page=24

## 근거 · 26쪽
안전 데이터를 더 많이 섞을수록 거짓 거절 비율이 두 데이터셋 모두에서 증가하며, 도움됨 데이터셋에서는 100% 안전 데이터에서도 약 0.05%로 드물지만 경계 데이터셋에서는 더 높다고 보고한다.

https://arxiv.org/pdf/2307.09288#page=26

## 근거 · 47쪽
4k 문맥 모델은 SCROLLS 같은 장문 벤치마크에서 좋아졌고 SQuAD에서는 성능 저하가 없었으며, 2k와 같은 아키텍처·하이퍼파라미터로 150B 토큰만 학습해 문맥 길이만 바꿨다.

https://arxiv.org/pdf/2307.09288#page=47

## 근거 · 47쪽
GQA는 MHA와 대부분 과제에서 비슷하고 평균적으로 MQA보다 낫게 나와, 34B와 70B Llama 2에서 MQA 대신 GQA를 선택했다.

https://arxiv.org/pdf/2307.09288#page=47

## 근거 · 77쪽
Llama 2는 최적화된 트랜스포머 아키텍처를 쓰는 자기회귀 언어모델이며, 튜닝 모델은 SFT와 RLHF로 인간 선호에 맞춘다.

https://arxiv.org/pdf/2307.09288#page=77

## 근거 · 77쪽
영어 외 언어와 모든 사용 상황은 검증되지 않았고, 배포 전에는 용도별 안전 테스트와 튜닝이 필요하다고 한계를 밝힌다.

https://arxiv.org/pdf/2307.09288#page=77

## 서지와 논증 관계
[[work-w4384918448]]

- [[relation-8]] · 판단 유보 · 판단 유보 → [[work-w2626778328]]
- [[relation-13]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-67]] · 판단 유보 · 판단 유보 → [[work-w3138516171]]
- [[relation-71]] · 판단 유보 · 판단 유보 → [[work-w2767989436]]

## 한계
저자들은 영어 중심으로만 시험했으며 모든 상황을 다룰 수 없다고 한계를 명시한다. 또한 배포 전 응용별 안전성 테스트와 튜닝이 필요하고, 예측 불가능한 부적절·부정확 응답이 나올 수 있다고 적는다(435-436).

[[argument]]
