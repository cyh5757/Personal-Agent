---
name: reading-22
description: "Improving language models by retrieving from trillions of tokens"
---

# Improving language models by retrieving from trillions of tokens

Sebastian Borgeaud, Arthur Mensch, Jordan Hoffmann, Trevor Y. Cai, Eliza Rutherford, Katie Millican, George van den Driessche, Jean-Baptiste Lespiau, Bogdan Damoc, Aidan Clark (2022) · https://arxiv.org/abs/2112.04426

arXiv v3 · [[category-3]] 언어모델 내부구조 · [[concept-3]] 충실성 · [[concept-14]] 내부표상 · [[concept-10]] 해석가능성 · [[concept-4]] 개연성

## 방법
대규모 텍스트 코퍼스에서 chunk 단위로 근접이웃을 검색하고, frozen BERT 임베딩과 chunked cross-attention을 결합한 RETRO를 학습·평가함; 또한 테스트-훈련 중복을 줄이기 위해 13-gram Jaccard 유사도로 중복 문서를 제거하고, overlap 수준별 filtered bits-per-byte로 성능을 재평가함.

## 논지
저자들은 트릴리언 토큰 규모의 검색 메모리를 붙인 RETRO가 파라미터 수를 크게 늘리지 않고도 언어모델 성능을 꾸준히 높이며, 일부 이득은 단순 암기보다 검색을 통한 명시적 이웃 복사와 지식 추출에서 온다고 주장함.

## 근거 · 1쪽
2T 토큰 데이터베이스에서 문서 chunk를 이전 chunk와의 유사도로 검색해 조건화하는 RETRO가, 25배 적은 파라미터로도 Pile에서 GPT-3/Jurassic-1급 성능을 보였고, fine-tuning 후에는 질의응답 같은 지식 집약 과제로 옮겨갈 수 있다고 말함.

https://arxiv.org/pdf/2112.04426#page=1

## 근거 · 16쪽
결론에서 저자들은 RETRO의 이득이 모델 크기만 키우는 방식과 독립적인 semi-parametric 접근에서 오며, 다만 성능 향상 중 일부는 test set leakage 때문일 수 있으니 그 역할을 더 분석해야 한다고 경고함.

https://arxiv.org/pdf/2112.04426#page=16

## 근거 · 26쪽
저자들은 사전학습된 baseline transformer를 고정한 뒤 retrieval encoder와 cross-attention만 새로 초기화해 fine-tuning하며, cross-attention을 6층부터 매 3층마다 넣는 방식이 가장 잘 작동했다고 적는다.

https://arxiv.org/pdf/2112.04426#page=26

## 근거 · 30쪽
ablation에서 relative encodings는 성능과 효율을 모두 개선했고, encoder를 이전 chunk로 조건화하는 것도 순수 개선을 주었으며, shared embeddings는 성능 차이가 거의 없었다고 보고한다.

https://arxiv.org/pdf/2112.04426#page=30

## 서지와 논증 관계
[[work-w4226082499]]

- [[relation-66]] · 판단 유보 · 반박 → [[work-w2934842096]]
- [[relation-133]] · 판단 유보 · 판단 유보 → [[work-w3011574394]]
- [[relation-135]] · 판단 유보 · 판단 유보 → [[work-w3021385998]]
- [[relation-136]] · 판단 유보 · 판단 유보 → [[work-w2064675550]]
- [[relation-145]] · 판단 유보 · 판단 유보 → [[work-w2122710056]]
- [[relation-155]] · 판단 유보 · 판단 유보 ← [[work-w4403344704]]

## 한계
Wikitext103처럼 작은 데이터에서는 scratch로 RETRO를 학습하면 추가 가중치 때문에 과적합이 커져 베이스라인보다 약해질 수 있고, 평가에는 training leakage가 섞일 수 있어 일부 개선은 누수의 영향을 받을 수 있다고 명시한다(154-156, 171-172, 181-182).

[[argument]]
