---
name: reading-2
description: "Neural Machine Translation of Rare Words with Subword Units"
---

# Neural Machine Translation of Rare Words with Subword Units

Rico Sennrich, Barry Haddow, Alexandra Birch (2016) · https://aclanthology.org/P16-1162/

ACL Anthology · [[category-2]] 순환신경망·시퀀스모델 · [[concept-7]] 희소성 대응 · [[concept-4]] 표현 학습 · [[concept-6]] 인코더-디코더 · [[concept-16]] 디코딩

## 방법
기존 RNN 기반 인코더-디코더 NMT에 소단위 분절을 결합했다. 드물거나 미등록 단어를 문자 n-그램 또는 BPE로 쪼개어 학습·디코딩하고, 소스/타깃을 따로 또는 합쳐서 BPE를 학습해 적용했다. WMT 2015 영어-독일어, 영어-러시아어에서 BLEU/CHRF3와 희귀어 unigram F1로 비교했다.

## 논지
희귀어와 미지어를 소단위로 표현하면 별도의 백오프 사전 없이도 개방어휘 번역이 가능하며, 백오프 사전보다 더 단순하고 더 효과적이다. 특히 BPE와 문자 bigram은 희귀어 번역을 개선했고, 조인트 BPE는 소스-타깃 세그먼트 일관성을 높여 더 좋은 결과를 냈다.

## 근거 · 1715쪽
저자는 희귀·미지 단어를 소단위로 인코딩해 NMT가 개방어휘 번역을 하게 하고, 이를 더 단순하고 효과적이라고 주장한다.

https://aclanthology.org/P16-1162.pdf#page=1

## 근거 · 1720쪽
저자는 서브워드 모델이 WDict 기준으로 BLEU 0.3–1.3, CHRF3 0.6–2만큼 향상시켰다고 보고하지만, BLEU와 CHRF3가 다르게 움직이고 언어쌍·분절 방식에 따라 결과가 달라지는 한계를 함께 적는다.

https://aclanthology.org/P16-1162.pdf#page=6

## 서지와 논증 관계
[[work-w1816313093]]

- [[relation-1]] · 검토 동의 · 보완 ← [[work-w2626778328]]
- [[relation-4]] · 판단 유보 · 판단 유보 ← [[work-w2767989436]]
- [[relation-6]] · 판단 유보 · 판단 유보 ← [[work-w2898627924]]

## 한계
소단위 분절이 항상 더 좋은 것은 아니며, 문자 bigram이나 BPE의 성능은 분절 일관성, 언어쌍, 어휘 크기, 데이터 양에 크게 좌우된다. 저자도 BLEU와 CHRF3 사이의 불일치, 모델 간 변동성, 그리고 비일관적 분절이 음역 오류를 유발하는 점을 한계로 든다.

[[argument]]
