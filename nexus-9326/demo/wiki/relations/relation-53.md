---
name: relation-53
description: "판단 유보 · 판단 유보 · 색인 #10 → #21"
---

# 판단 유보 · 판단 유보 · 색인 #10 → #21

비교 대상으로 고른 이유 · 직접 인용

두 문헌은 둘 다 대규모 데이터와 전이 학습의 효과를 말하지만, 하나는 자동 프롬프트의 유용성과 한계, 다른 하나는 NLI 코퍼스와 전이 성능에 관한 내용이다. attention 가중치가 설명이 될 수 있는가라는 질문이나 Jain/Wallace, Wiegreffe/Pinter의 직접 논쟁은 본 발췌문에 없다. 따라서 특정 전제에 대한 지지·반박 관계로 정렬할 근거가 부족하고, 범위가 다른 일반적 유사성만 확인된다.

## 논증을 제시한 글 · [[reading-9]]
AutoPrompt: Eliciting Knowledge from Language Models with Automatically Generated Prompts

AUTOPROMPT는 자동 생성 프롬프트가 기존 probing 방법의 실용적 대안이며, 일부 데이터가 적은 설정에서는 finetuning보다 더 효과적일 수 있다고 본다. 다만 자체로는 해석 가능성이 낮고, 불균형 데이터에서는 한계가 있으며, 이는 여러 작업에 대한 한 도구일 뿐이라고 제한한다.

4230쪽 · https://aclanthology.org/2020.emnlp-main.346.pdf#page=9

## 비교 대상 · [[reading-19]]
A large annotated corpus for learning natural language inference

이 NLI 말뭉치 논문은 대규모 고품질 corpus가 sentence meaning의 representation-learning 모델을 학습하는 데 도움이 되고, transfer를 통해 SICK에서 좋은 성능을 얻을 수 있다고 본다. 그러나 작은 RTE-3 학습셋에서는 적응이 잘 안 되어 경쟁력 있는 성능을 내지 못했다고 보고한다.

632쪽 · https://aclanthology.org/D15-1075.pdf#page=1

## 최초 제안과 이견 · 판단 유보
두 문서는 모두 언어모델/추론 모델의 성능과 지식 활용을 다루지만, 하나는 자동 프롬프트의 한계와 장점을, 다른 하나는 NLI 데이터셋의 규모와 성능 향상을 다루어 동일한 구체 주장으로 정렬되지 않는다. 따라서 직접적인 지지·반박 관계는 증명되지 않는다.

제시된 두 발췌문은 서로 다른 연구 주장을 담고 있어 직접적인 지지·반박 관계로 정렬되지 않습니다. 왼쪽은 자동 프롬프트가 언어모델의 지식을 이끌어낼 수 있다는 점과 그 한계(수작업 프롬프트의 부담, 특정 태스크에서의 성능)를 말하고, 오른쪽은 대규모 NLI 주석 코퍼스를 소개하며 규모 증가가 모델 성능 향상에 기여했다는 점을 말합니다. 동일한 구체 주장이나 조건부 검증의 대상이 아니므로, 관계는 정당하게 'unresolved'입니다.

## 독립 검토
두 발췌문은 각각 자동 프롬프트와 NLI 코퍼스의 효용을 말할 뿐, attention 가중치가 설명이 될 수 있는가라는 동일한 쟁점이나 특정 전제에 대한 직접 반박을 다루지 않는다.

## 남은 반론
한계는 분명하다: 첫 문헌은 prompt/probing에 관한 내용이고, 둘째는 데이터 규모와 전이 성능에 관한 내용이어서, attention 설명 논쟁이나 Jain/Wallace·Wiegreffe/Pinter의 직접 주장과는 정렬할 수 없다.

[[argument]] · [[escalations]]
