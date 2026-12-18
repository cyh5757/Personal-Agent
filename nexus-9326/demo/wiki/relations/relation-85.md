---
name: relation-85
description: "문헌 소개 · 판단 유보 · 색인 #35 → #15"
---

# 문헌 소개 · 판단 유보 · 색인 #35 → #15

비교 대상으로 고른 이유 · 직접 인용

좌측은 후속 해설이 원 논문의 입장을 요약한 것이고, 우측은 그 요약 자체이므로 독립적 지지나 반박이 아니라 보고 관계이다. Wiegreffe와 Pinter의 직접 반박은 별도 문장으로 언급되지만, 제공된 절만으로는 초기 주장에 대한 직접 대립을 좌우 쌍으로 정렬하기 어렵다. 따라서 이 선택쌍은 가장 보수적으로 reports가 맞다.

## 논증을 제시한 글 · [[reading-33]]
Round and Round We Go! What makes Rotary Positional Encodings useful?

초기 논문은 attention weight와 다른 설명 기법의 상관이 낮고, attention weight를 섞어도 예측이 거의 변하지 않는다는 관찰로 attention은 설명으로 쓸 수 없다고 결론지었다.

4쪽 · https://arxiv.org/pdf/2410.06205#page=4

## 비교 대상 · [[reading-14]]
Is Attention Explanation? An Introduction to the Debate

해설 논문은 이 논쟁의 출발점으로서 초기 논문이 attention weight의 낮은 상관과 counterfactual shuffle 실험을 근거로 attention 불가설명을 주장했다고 요약한다.

3890쪽 · https://aclanthology.org/2022.acl-long.269.pdf#page=2

## 최초 제안과 이견 · 반박
원문은 Jain과 Wallace의 두 번째 주장(가중치 수정 실험의 해석)에 대해 Wiegreffe와 Pinter가 직접 이의를 제기했다고 명시하므로, SOURCE가 TARGET의 해당 전제에 대한 직접 반박을 보고하는 관계다. 다만 이는 attention이 설명이 될 수 있는지 전체에 대한 일반적 결론이 아니라, 수정된 가중치 실험의 적절성에 대한 범위 제한된 반박이다.

해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 제공된 SOURCE는 RoPE/positional encoding에 관한 2025년 논문 요약일 뿐, Jain–Wallace(2019)와 Wiegreffe–Pinter(2019)의 논쟁이나 ‘attention as explanation’에 대한 직접 반박을 다루지 않습니다. 따라서 TARGET가 말하는 특정 주장(가중치 수정 실험에 대한 이의 제기, 재학습 필요성)은 SOURCE에서 확인되지 않아 refutes 관계로 성립하지 않습니다.

## 독립 검토
해당 대목에서 인용 대상과 인용 방향을 함께 확인하지 못했습니다. 좌측은 후속 해설이 Jain and Wallace (2019)의 관찰과 결론을 요약한 것이고, 우측도 같은 해설문이 그 시작점을 설명하는 부분이라 보고 관계는 맞습니다. 다만 질문은 Wiegreffe와 Pinter의 직접 반박과 후속 검증까지 포함한 범위를 요구하는데, 제시된 쌍은 그 직접 반박의 실질 내용이나 후속 조건 변경 검증을 담지 않아 해당 범위의 정렬 근거가 부족합니다.

## 남은 반론
경계는 Jain and Wallace의 ‘attention cannot be used as a means of explanation’라는 결론과 Wiegreffe and Pinter의 ‘가중치만 바꾸는 실험은 real attention-based model이 아니다’라는 직접 반박을 동일한 보고 관계로 묶을 수 있는지입니다. 제공된 절만으로는 두 번째 문장의 화자와 대상이 분리되어 있어, 후속 연구의 조건 변경 검증까지 포함한 인과적·논박적 연결로 확장할 수 없습니다.

[[argument]] · [[escalations]]

## 인용 행위 대조
발화 판정 유보

본문은 TARGET의 입장을 설명하거나 비판하지 않고, RoPE의 동작을 설명하는 문맥에서 Bibal et al. (2022)을 괄호 인용으로만 언급합니다. 인용된 문장은 '높은 attention score가 의미 있는 선호를 뜻하는지'가 논쟁 중이라는 일반적 상태를 말할 뿐, SOURCE AUTHORS가 TARGET의 전제·방법·추론을 직접 चुनौती하지는 않습니다. 독립적인 실험 결과도 제시하지 않습니다.

가장 강한 반읽기는 SOURCE가 독립적으로 ‘어텐션은 설명이 아니다’를 검증한 것이 아니라, 특정 모델 구조에서의 값 벡터 축소 현상을 RoPE의 작동 방식으로 해석한 것에 가깝다는 점이다. 따라서 대상 주장의 범위를 넘는 일반적 반박으로 쓰기 어렵고, 수정된 attention 분포를 실제 재학습 모델로 재현해야 한다는 전제가 남는다.
