---
name: reading-19
description: "Learning Deep Transformer Models for Machine Translation"
---

# Learning Deep Transformer Models for Machine Translation

Qiang Wang, Bei Li, Tong Xiao, Jingbo Zhu, Changliang Li, Derek F. Wong, Lidia Sam Chao (2019) · https://aclanthology.org/P19-1176/

ACL Anthology · [[category-6]] 비교·한계 · [[concept-3]] 트랜스포머 · [[concept-6]] 인코더-디코더 · [[concept-7]] 자기어텐션 · [[concept-12]] 아키텍처 깊이

## 방법
번역용 Transformer에서 포스트-노름과 프리-노름을 비교하고, 깊은 인코더 학습을 위해 layer normalization 위치를 조정하며, 이전 층들을 동적으로 선형 결합하는 DLCL을 도입해 WMT En-De, NIST Zh-En, WMT18 Zh-En에서 평가했다.

## 논지
얕은 표준 Transformer보다 깊은 인코더가 더 좋은 성능을 낼 수 있으며, 특히 프리-노름과 DLCL을 쓰면 20~30층 수준의 깊은 모델을 안정적으로 학습해 Transformer-Big를 BLEU와 효율성 면에서 앞설 수 있다고 주장한다.

## 근거 · 1810쪽
이 논문은 두 가지 핵심 아이디어로 진짜로 깊은 Transformer가 Transformer-Big를 능가할 수 있다고 제안하며, WMT16 En-De와 NIST/WMT18 Zh-En에서 0.4~2.4 BLEU 향상과 더 작은 모델, 더 빠른 학습을 보고한다.

https://aclanthology.org/P19-1176.pdf#page=1

## 근거 · 1817쪽
깊이가 30층을 넘으면 더 이상 이득이 없고 메모리 소모가 커져 효율적으로 학습하기 어렵다고 분석하며, 깊은 인코더가 디코더보다 더 유망하다고 결론짓는다.

https://aclanthology.org/P19-1176.pdf#page=8

## 서지와 논증 관계
[[work-w2963542740]]

- [[relation-18]] · 판단 유보 · 판단 유보 → [[work-w1816313093]]
- [[relation-25]] · 판단 유보 · 판단 유보 → [[work-w1815076433]]
- [[relation-29]] · 판단 유보 · 판단 유보 → [[work-w2130942839]]
- [[relation-34]] · 판단 유보 · 판단 유보 → [[work-w2133564696]]
- [[relation-38]] · 판단 유보 · 지지 ← [[work-w3171649327]]
- [[relation-39]] · 판단 유보 · 지지 ← [[work-w3040573126]]
- [[relation-40]] · 판단 유보 · 판단 유보 ← [[work-w3102816807]]
- [[relation-41]] · 검토 동의 · 보완 ← [[work-w3066373881]]
- [[relation-44]] · 판단 유보 · 지지 → [[work-w2626778328]]
- [[relation-57]] · 판단 유보 · 판단 유보 → [[work-w2767989436]]
- [[relation-58]] · 검토 동의 · 보완 → [[work-w2964093309]]
- [[relation-69]] · 판단 유보 · 판단 유보 ← [[work-w3030520226]]

## 한계
아키텍처를 깊게 만들수록 메모리와 학습 자원이 많이 들고, 깊이가 30층을 넘으면 추가 이득이 거의 없으며, 디코더를 깊게 하는 것은 BLEU 향상은 작고 생성 속도 저하가 커서 덜 유망하다고 본다.

[[argument]]
