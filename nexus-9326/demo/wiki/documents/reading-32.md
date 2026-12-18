---
name: reading-32
description: "A Primer on the Inner Workings of Transformer-based Language Models"
---

# A Primer on the Inner Workings of Transformer-based Language Models

Javier Ferrando, Gabriele Sarti, Arianna Bisazza, Marta R. Costa‐jussà (2024) · https://arxiv.org/abs/2405.00208

arXiv v3 · [[category-2]] 설명 가능성 논쟁 · [[concept-1]] attention 가중치 · [[concept-2]] 설명성 · [[concept-3]] 충실성 · [[concept-7]] 반박

## 방법
이 문서는 Transformer 기반 언어모델의 내부 동작을 해석하는 기법들을 정리한 프라이머로, attention 가중치의 해석을 포함해 입력 기여, 구성요소 중요도, 개입, 프로빙, SAE, logit lens 등을 체계적으로 분류하고 설명한다. 특히 설명 가능성 논쟁과 관련해서는 attention weight만으로는 충실한 설명이 아닐 수 있다는 한계를 함께 소개한다.

## 논지
저자는 attention 가중치가 항상 설명이 되는 것은 아니며, 최근 연구는 값 벡터의 크기나 출력-값 가중 벡터, 거리 기반 분석, rollout 같은 보완적 방법이나 개입 기반 방법이 더 신뢰할 수 있는 해석을 제공할 수 있다고 정리한다. 즉, attention은 특정 조건에서는 유용한 신호지만, 단독으로는 모델 예측의 원인이나 설명으로 일반화하기 어렵다고 본다.

## 근거 · 7쪽
attention weights만으로 중간 토큰 기여를 재는 것은 불충실할 수 있어 값 벡터의 노름, output-value-weighted vector, 거리 기반 분석 같은 대안이 제안되며, attention rollout도 사용되지만 단순한 가정 때문에 최근 비판받았다고 정리한다.

https://arxiv.org/pdf/2405.00208#page=7

## 근거 · 12쪽
개입 기반 회로 분석은 입력 템플릿과 counterfactual 데이터 설계가 필요하고, 중요 부분을 가리려면 인간의 수동 검토가 필요하며, 개입이 downstream의 2차 효과나 self-repair를 유발해 결론을 어렵게 만들 수 있다고 한계를 명시한다.

https://arxiv.org/pdf/2405.00208#page=12

## 근거 · 34쪽
attention을 설명으로 보는 논쟁이 존재한다고만 언급하며, 이 구간 자체는 그 논쟁의 세부 주장이나 반박 실험을 제시하지 않는다.

https://arxiv.org/pdf/2405.00208#page=34

## 근거 · 31쪽
이 논문은 Transformer 해석가능성 방법의 개관과 그로부터 얻은 통찰을 정리한 서베이이며, 앞으로는 이런 통찰을 실제 디버깅·안전 개선에 적용하는 쪽이 중요하다고 본다.

https://arxiv.org/pdf/2405.00208#page=31

## 근거 · 39쪽
이 블록은 transformer NMT에서 attention weights가 단어 정렬에는 실패하지만 예측 설명에는 상당 부분 유용하다고 보고한 2021년 논문을 포함해, attention 설명 논쟁과 관련된 선행연구들을 나열한다.

https://arxiv.org/pdf/2405.00208#page=39

## 근거 · 43쪽
이 블록은 'attention is not explanation'이라는 2019년 반박 논문과 함께, 해석가능성·인과 분석·probes 관련 문헌을 묶어 제시하지만, 현재 발췌 자체에는 저자 실험 결과가 없다.

https://arxiv.org/pdf/2405.00208#page=43

## 근거 · 56쪽
LayerNorm을 고정된 σ 아래에서 선형 항과 편향으로 분해한 뒤, 다음 선형층의 가중치와 편향에 접어 넣는 공식을 제시한다.

https://arxiv.org/pdf/2405.00208#page=56

## 근거 · 57쪽
SAE 구현에서 죽은 특징을 줄이기 위해 재샘플링, ghost gradients, Adam β1=0 설정, decoder 행 노름 제약 완화 같은 선택지를 비교해 언급한다.

https://arxiv.org/pdf/2405.00208#page=57

## 서지와 논증 관계
[[work-w4396648991]]

- [[relation-73]] · 검토 동의 · 문헌 소개 → [[work-w2934842096]]
- [[relation-84]] · 검토 동의 · 문헌 소개 → [[work-w4285175926]]
- [[relation-112]] · 판단 유보 · 판단 유보 → [[work-w2282821441]]
- [[relation-114]] · 판단 유보 · 판단 유보 → [[work-w4386794314]]
- [[relation-118]] · 판단 유보 · 판단 유보 → [[work-w2968210605]]
- [[relation-151]] · 판단 유보 · 판단 유보 → [[work-w3115320986]]
- [[relation-152]] · 판단 유보 · 판단 유보 → [[work-w3006881356]]
- [[relation-153]] · 판단 유보 · 판단 유보 → [[work-w3187418919]]
- [[relation-166]] · 판단 유보 · 판단 유보 → [[work-w243674950]]
- [[relation-169]] · 판단 유보 · 판단 유보 → [[work-w1746111881]]
- [[relation-179]] · 판단 유보 · 문헌 소개 → [[work-w3092292656]]
- [[relation-195]] · 판단 유보 · 판단 유보 → [[work-w3098267758]]
- [[relation-200]] · 판단 유보 · 판단 유보 → [[work-w3021385998]]
- [[relation-202]] · 판단 유보 · 판단 유보 → [[work-w4312158082]]
- [[relation-213]] · 판단 유보 · 판단 유보 ← [[work-w7152006522]]
- [[relation-221]] · 판단 유보 · 판단 유보 → [[work-w3125508822]]

## 한계
실질적 논증이나 실험 결과가 거의 없고, 대부분이 참고문헌 열거와 수식 부록이라서 attention 가중치의 설명 가능 여부에 대한 저자 고유의 검증 결론을 이 부분만으로는 확인하기 어렵다(블록 399–432).

[[argument]]
