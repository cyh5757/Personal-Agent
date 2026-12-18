---
name: reading-7
description: "Pharmacovigilance from social media: mining adverse drug reaction mentions using sequence labeling with word embedding cluster features"
---

# Pharmacovigilance from social media: mining adverse drug reaction mentions using sequence labeling with word embedding cluster features

Azadeh Nikfarjam, Abeed Sarker, Karen O’Connor, Rachel Ginn, Graciela Gonzalez‐Hernandez (2015) · https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

PubMed Central · [[category-4]] 검증 방법론 · [[concept-13]] 특징 추출 · [[concept-2]] 설명성 · [[concept-11]] 신뢰성

## 방법
사회관계망 글에서 ADR(부작용) 언급을 추출하기 위해 CRF 기반 순차 라벨링을 사용하고, 문맥·lexicon·POS·부정·워드임베딩 클러스터 특징을 결합했다. 비지도 학습으로 100만 개 이상 미라벨 사용자 글에서 word2vec 임베딩과 클러스터를 만들고, DS와 Twitter에서 성능을 비교했다(블록 43-59, 99-123).

## 논지
임베딩 클러스터 특징을 더하면 비공식적 소셜미디어 텍스트에서도 ADR 추출 성능이 유의하게 좋아지며, 특히 적은 라벨 데이터 환경에서 재현율 향상과 F-측정 향상에 도움이 된다는 결과를 제시한다(블록 99, 112, 127-128, 156-157).

## 근거 · 본문 4문단
ADRMine는 DS와 Twitter에서 여러 기준선보다 우수했고, 특히 클러스터 특징이 재현율과 F값을 끌어올렸다. DS F=0.821, Twitter F=0.721이며, 클러스터가 없는 버전보다 성능이 좋아졌다(블록 99, 109, 112, 127-128, 156).

https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

## 근거 · 본문 130문단
오류 분석에서 위양성은 주로 indication이나 비-ADR 임상표현과의 혼동에서 왔고, 위음성은 긴 서술형 표현, 맥락 부족, 관용표현, 철자 오류와 관련되었다. 이는 더 긴 문맥, 감성분석, 문장 단순화 같은 추가 특징이 필요함을 시사한다(블록 150, 154).

https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

## 서지와 논증 관계
[[work-w2171469118]]

- [[relation-6]] · 판단 유보 · 판단 유보 ← [[work-w2968210605]]
- [[relation-51]] · 판단 유보 · 판단 유보 ← [[work-w2934842096]]
- [[relation-182]] · 판단 유보 · 판단 유보 ← [[work-w4225323865]]
- [[relation-192]] · 판단 유보 · 판단 유보 → [[work-w2113459411]]
- [[relation-194]] · 판단 유보 · 판단 유보 ← [[work-w4387355345]]

## 한계
Twitter는 주제·문맥이 더 모호하고 주석 데이터도 적어서 DS보다 성능이 낮았고, 긴 서술형 표현·짧거나 불완전한 문장·관용표현·철자 오류가 주된 오류 원인으로 남았다(블록 134-135, 149-154).

[[argument]]
