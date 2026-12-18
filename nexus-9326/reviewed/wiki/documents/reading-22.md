---
name: reading-22
description: "Depth Growing for Neural Machine Translation"
---

# Depth Growing for Neural Machine Translation

Lijun Wu, Yi-Ren Wang, Yingce Xia, Fei Tian, Fei Gao, Tao Qin, Jianhuang Lai, Tie‐Yan Liu (2019) · https://aclanthology.org/P19-1558/

ACL Anthology · [[category-4]] 효율성과 확장성 · [[concept-3]] 트랜스포머 · [[concept-6]] 인코더-디코더 · [[concept-1]] 어텐션 · [[concept-12]] 아키텍처 깊이

## 방법
2단계 학습으로 먼저 6-블록 Transformer 하위 모듈을 학습·고정한 뒤, 위에 2블록 상위 모듈을 추가해 cross-module residual connection, hierarchical encoder-decoder attention, deep-shallow decoding을 적용해 깊이를 늘리는 방법이다.

## 논지
단순히 블록을 더 쌓는 것만으로는 NMT 깊이 확장이 잘 되지 않지만, 제안한 성장식 학습 전략은 깊은 Transformer를 안정적으로 구성해 WMT14 En→De/En→Fr에서 기준선보다 BLEU를 높인다.

## 근거 · 5558쪽
직접 블록을 더 쌓는 방식은 성능 향상이 없거나 오히려 떨어지며, 저자들은 이를 넘기기 위해 더 깊은 NMT를 만들기 위한 두 단계 접근과 세 가지 설계 요소를 제안한다고 밝힌다.

https://aclanthology.org/P19-1558.pdf#page=1

## 근거 · 5561쪽
실험에서 제안법은 WMT14 En→De에서 29.92 BLEU, En→Fr에서 43.27 BLEU를 얻어 강한 Transformer 기준선보다 각각 1.0, 0.6 BLEU 향상했으며, 통계적으로 유의하다고 보고한다.

https://aclanthology.org/P19-1558.pdf#page=4

## 서지와 논증 관계
[[work-w2964093309]]

- [[relation-20]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-31]] · 판단 유보 · 판단 유보 → [[work-w2130942839]]
- [[relation-36]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-42]] · 판단 유보 · 관점 차이 ← [[work-w3102816807]]
- [[relation-43]] · 판단 유보 · 조건 한정 ← [[work-w3066373881]]
- [[relation-58]] · 검토 동의 · 보완 ← [[work-w2963542740]]
- [[relation-61]] · 판단 유보 · 문헌 소개 → [[work-w2898627924]]

## 한계
실험은 Transformer에 대해서만 제시되었고, 저자도 모든 모듈을 한 번에 공동학습하면서 복잡도를 최소화하는 방식은 남은 과제로 둔다. 또한 직접 적층은 성능 향상이 없거나 하락해 깊이 확장의 일반적 어려움을 남긴다.

[[argument]]
