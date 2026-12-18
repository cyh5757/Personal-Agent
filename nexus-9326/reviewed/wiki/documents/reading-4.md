---
name: reading-4
description: "Neural Machine Translation of Rare Words with Subword Units"
---

# Neural Machine Translation of Rare Words with Subword Units

Rico Sennrich, Barry Haddow, Alexandra Birch (2016) · https://aclanthology.org/P16-1162/

ACL Anthology · [[category-3]] 번역 및 생성 · [[concept-11]] 희귀어 처리 · [[concept-6]] 인코더-디코더

## 방법
기존 인코더-디코더 순환 신경망 NMT에 대해, 희귀어와 미등록어를 문자보다 긴/짧은 중간 단위인 서브워드로 분절해 학습·번역하고, BPE로 소스·타깃 어휘를 구성한 뒤 BLEU/CHRF3와 unigram F1로 비교 평가했다.

## 논지
서브워드 단위로 희귀어를 표현하면 별도 백오프 사전 없이도 개방 어휘 번역이 가능하며, 기존의 큰 어휘+사전 백오프보다 더 단순하고 효과적이라는 점을 보였다. 영어→독일어와 영어→러시아어에서 희귀어/미등록어 번역이 개선되고, 전체 BLEU/CHRF3도 상승했다.

## 근거 · 1715쪽
저자는 고정 어휘의 word-level NMT가 개방 어휘 문제를 해결하지 못한다고 보고, 희귀·미등록어를 서브워드 연쇄로 인코딩하는 더 단순하고 효과적인 방법을 제안한다.

https://aclanthology.org/P16-1162.pdf#page=1

## 근거 · 1723쪽
결론에서 저자는 서브워드 표현이 백오프 번역 모델 없이도 개방 어휘 번역을 가능하게 하며, 희귀어와 미등록어 번역에서 성능 향상을 보였다고 정리한다.

https://aclanthology.org/P16-1162.pdf#page=9

## 서지와 논증 관계
[[work-w1816313093]]

- [[relation-3]] · 판단 유보 · 판단 유보 ← [[work-w2626778328]]
- [[relation-13]] · 판단 유보 · 판단 유보 ← [[work-w4384918448]]
- [[relation-14]] · 판단 유보 · 판단 유보 ← [[work-w2767989436]]
- [[relation-15]] · 검토 동의 · 문헌 소개 → [[work-w1815076433]]
- [[relation-16]] · 판단 유보 · 지지 → [[work-w2130942839]]
- [[relation-17]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-18]] · 판단 유보 · 판단 유보 ← [[work-w2963542740]]
- [[relation-19]] · 판단 유보 · 판단 유보 ← [[work-w3102816807]]
- [[relation-20]] · 판단 유보 · 판단 유보 ← [[work-w2964093309]]
- [[relation-62]] · 판단 유보 · 지지 ← [[work-w3066373881]]
- [[relation-63]] · 판단 유보 · 판단 유보 ← [[work-w2898627924]]

## 한계
개선 폭은 주로 희귀어에 집중되며 테스트 집합의 9~11% 정도에 해당한다. 또한 분절 불일치와 모호한 음역 때문에 삽입·삭제 오류가 생길 수 있고, BPE-J90k처럼 결합 분절이 더 일관적이지만 여전히 난점이 남는다. 저자도 분할 규모 선택은 다소 임의적이며, 최적 어휘 크기와 더 나은 bilingually informed segmentation은 후속 과제로 남는다고 밝혔다.

[[argument]]
