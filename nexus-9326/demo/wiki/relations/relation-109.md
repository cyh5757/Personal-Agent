---
name: relation-109
description: "반박 · 판단 유보 · 색인 #52 → #28"
---

# 반박 · 판단 유보 · 색인 #52 → #28

비교 대상으로 고른 이유 · 관련 문헌 색인

왼쪽은 IOI에서 고 attention head가 아니라 activation patching으로 찾은 head가 예측에 기여하며, “high-attention heads are not necessarily causal”라고 직접 말해 attention weight만으로는 설명이 되지 않는다는 기존 전제를 제한한다. 오른쪽은 attention weight만으로는 모델 행동의 causal explanation을 만들 수 없다고 명시한다. 다만 왼쪽은 attention 자체의 전면 부정이 아니라, 특정 과제와 조건에서 causal head와 high-attention head가 다를 수 있음을 보인 후속 검증이므로, 오른쪽의 강한 일반 주장에 대한 직접 반박으로 연결된다.

## 논증을 제시한 글 · [[reading-47]]
Causally Grounded Mechanistic Interpretability for LLMs with Faithful Natural-Language Explanations

모델의 high-attention head는 반드시 인과적 설명이 될 수 없고, attention 기반 인과 설명은 높은 attention만으로는 신뢰할 수 없다는 점을 보여준다.

1쪽 · https://arxiv.org/pdf/2603.09988#page=1

## 비교 대상 · [[reading-26]]
Why Attention is Not Explanation: Surgical Intervention and Causal Reasoning about Neural Models.

attention weights alone cannot be used as causal explanations for model behavior.

1780쪽 · https://aclanthology.org/2020.lrec-1.220.pdf#page=1

## 최초 제안과 이견 · 지지
양쪽 모두 attention layer/weights가 모델 행동의 인과적 설명이 될 수 없다고 명시하므로, 동일한 정확한 주장에 대한 독립적 지지다. 다만 범위는 주의 가중치 기반 설명 전반이며, 후속 문헌의 실험적 조건이나 평가 방식은 이 발췌만으로는 특정되지 않는다.

제시된 SOURCE 발췌는 특정 후속 연구의 저자·주장에 대한 직접 인용이 아니라, 2026년 논문의 초록에서 2020년 논문을 단지 참고문헌으로만 나열한 형태입니다. 따라서 TARGET의 ‘attention layer/weight만으로 인과적 설명이 불가능하다’는 정확한 주장과 SOURCE의 서술을 독립적 지지 관계로 연결할 근거가 없습니다. 또한 질문에 포함된 Jain과 Wallace, Wiegreffe와 Pinter의 직접 반박, 조건을 바꿔 검증한 후속 연구 내용은 이 발췌들에 나타나지 않습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 왼쪽은 IOI에서 activation patching으로 특정 head의 인과적 중요성을 보였을 뿐, attention weight만으로는 설명이 안 된다는 직접 반박이나 “high-attention head는 반드시 인과적 설명이 될 수 없다”는 명시적 비판이 없습니다. 오른쪽은 attention layer로부터 인과적 설명이 불가능하다고 일반 주장하지만, 왼쪽과의 연결은 조건부 검증일 뿐 직접 refutation으로 읽기 어렵습니다.

## 남은 반론
경계는 attention weight vs causally important head의 구분입니다. 왼쪽은 causal head 식별 결과이지 attention weights alone의 일반적 무효화를 입증한 것이 아니어서, 과제(IOI)와 방법(activation patching)에 한정된 범위를 넘어선 반박은 불가합니다.

[[argument]] · [[escalations]]
