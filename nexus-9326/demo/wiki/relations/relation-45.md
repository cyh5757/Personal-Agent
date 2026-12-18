---
name: relation-45
description: "문헌 소개 · 판단 유보 · 색인 #18 → #6"
---

# 문헌 소개 · 판단 유보 · 색인 #18 → #6

비교 대상으로 고른 이유 · 직접 인용

좌측은 후속 연구가 attention의 설명 가능성 논쟁을 배경으로 삼아 구조가 attention에 반영되는지 시험했다고 설명한다. 우측은 original paper가 soft alignment를 도입하고 정렬이 직관과 잘 맞는다고 본다는 보고이다. 그러나 우측이 attention 가중치가 예측의 설명이라는 일반 명제를 직접 주장한다고 보기에는 범위가 더 좁고, 좌측의 Jain/Wallace 전제에 대한 직접 반박이나 조건을 바꾼 검증으로 연결될 만큼의 명시적 대응은 없다. 따라서 관계는 단순 보고이다.

## 논증을 제시한 글 · [[reading-16]]
Attention Can Reflect Syntactic Structure (If You Let It)

출처는 어텐션이 해석 메커니즘으로서 주목받아 왔고, 최근 논쟁에 대응하려고 mBERT를 파싱 목표로 미세조정해 어텐션 패턴의 구조 표현 여부를 시험했다고 말한다.

3031쪽 · https://aclanthology.org/2021.eacl-main.264.pdf#page=1

## 비교 대상 · [[reading-6]]
Neural Machine Translation by Jointly Learning to Align and Translate

대상은 소스 문장이 설명한 바와 같이, 소스 문장/입력에서 목표 단어 예측에 관련된 부분을 자동으로 찾는 soft alignment를 제안하고, qualitative analysis에서 그 정렬이 직관과 잘 맞는다고 주장한다.

1쪽 · https://arxiv.org/pdf/1409.0473#page=1

## 최초 제안과 이견 · 판단 유보
두 문헌은 모두 attention/soft-alignment이 구조나 예측과 연결될 수 있음을 다루지만, 하나는 attention이 설명이 될 수 있는지에 대한 후속 논쟁 맥락의 일반적 언급이고 다른 하나는 기계번역에서의 정렬 학습 제안이어서, Jain과 Wallace의 특정 주장이나 Wiegreffe와 Pinter의 직접 반박과의 정확한 대응을 이 발췌만으로는 특정할 수 없다.

두 발췌는 같은 ‘attention/정렬’ 주제를 다루지만, 왼쪽은 다국어 mBERT에서 의존구문이 attention 패턴에 반영되는지와 ‘최근 논쟁’을 검토하겠다고만 말하고, 오른쪽은 기계번역에서 소스 문장의 관련 부분을 soft하게 찾는 정렬을 학습해 번역 성능과 정성적 정렬이 직관과 맞는다고 주장합니다. 따라서 왼쪽이 오른쪽 논문의 구체적 주장(정렬 학습, 직관과의 합치)을 직접 지칭하거나, 반대로 오른쪽이 Jain과 Wallace의 전제나 Wiegreffe와 Pinter의 반박을 다룬다고 볼 근거가 없습니다. 주어진 문장만으로는 두 논문의 정확한 대응이나 논쟁적 입장 관계를 특정할 수 없으므로 unresolved가 타당합니다.

## 독립 검토
좌측은 attention이 구문 구조를 반영할 수 있는지와 파싱 목적 미세조정 후에도 유사한 구조가 attention에 나타나는지를 다루며, 우측은 soft alignment가 목표 단어 예측에 관련된 부분을 자동으로 찾고 직관과 잘 맞는다고 말한다. 둘은 같은 질문의 다른 측면을 다루지만, 우측이 설명 메커니즘 논쟁이나 조건을 바꾼 검증에 대한 직접 대응을 명시하지 않아 reports로 고정하기엔 근거가 부족하다.

## 남은 반론
범위의 경계는 ‘attention이 예측의 설명인가’라는 일반 명제와 ‘source sentence의 관련 부분을 soft alignment로 찾는 번역 정렬’이라는 특정 기법을 동일시할 수 없다는 점이다. 특히 후속 연구의 조건 변경 검증은 구조 반영 여부에 대한 것이지, 우측의 직관적 정렬 주장 자체를 직접 반박하거나 지지한 것은 아니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
문헌 소개

대상 논문은 Bahdanau, Cho, Bengio가 신경기계번역에서 정렬과 번역을 함께 학습하는 주장을 소개된 문맥의 중심 인물로 다룬다. 바로 앞 문맥은 Transformer와 self-attention의 설명이고, 인용 대상 직후에는 attention mechanism을 제안한 Bahdanau et al. (2014)로 연결된다.

가장 강한 역읽기는 SOURCE가 attention이 어떤 구조를 반영할 수 있다는 일반 성질을 언급했을 뿐, 번역 품질 향상을 위해 선택된 soft alignment 설계의 필요성이나 병목 가설을 직접 지지한 것은 아니라는 점이다. 따라서 동일 주장으로 보기 어렵다.
