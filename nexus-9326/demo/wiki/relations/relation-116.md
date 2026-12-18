---
name: relation-116
description: "판단 유보 · 판단 유보 · 색인 #49 → #54"
---

# 판단 유보 · 판단 유보 · 색인 #49 → #54

비교 대상으로 고른 이유 · 직접 인용

설명의 조건을 한정한 쪽이 화살표와 반대입니다. 후속 검토에서 방향을 확인하세요.

## 논증을 제시한 글 · [[reading-44]]
The elephant in the interpretability room: Why use attention as explanation when we have saliency methods?

어텐션은 예측 설명으로 쓸 수 있는지 불분명하며, 모델 개발자에게 입력 중요도 설명을 제공하는 용도에는 어텐션보다 입력 saliency 방법이 더 적합하다고 주장한다.

149쪽 · https://aclanthology.org/2020.blackboxnlp-1.14.pdf#page=1

## 비교 대상 · [[reading-49]]
Attention Interpretability Across NLP Tasks

다양한 NLP 과제에서, 특히 어텐션이 예측에 필수적인 경우에는 어텐션 가중치가 해석 가능하고 특징 중요도와 상관되며, 단순한 게이팅으로 축소될 수 없는 범위에서만 그렇다고 주장한다.

1쪽 · https://arxiv.org/pdf/1909.11218#page=1

## 최초 제안과 이견 · 조건 한정
SOURCE는 어텐션 설명의 유용성을 일반적으로 의심하며 saliency를 더 적합하다고 본 반면, TARGET은 어텐션이 예측에 필수적인 과제에서만 해석 가능하다고 범위를 제한해 주장하므로, TARGET이 SOURCE의 전제를 조건부로 좁히는 관계이다.

SOURCE는 어텐션이 예측 설명으로서 불분명하며, 입력 saliency가 모델 개발자용 중요도 설명에 더 적합하다고 본다. TARGET은 텍스트 분류에서는 어텐션이 성능에 영향을 주지 않아 해석 논의가 부정확할 수 있지만, NLI/NMT처럼 균일 어텐션이 성능을 크게 저해해 어텐션이 모델의 핵심 구성요소인 과제에서는 해석 논의가 더 타당하다고 제한한다. 따라서 SOURCE의 일반적 회의론을 TARGET이 과제 의존적 범위로 좁히는 관계로 볼 수 있다.

## 독립 검토
설명의 조건을 한정한 쪽이 화살표와 반대입니다. 후속 검토에서 방향을 확인하세요.

## 남은 반론
이전 판단과 원문 대목을 함께 확인하세요.

[[argument]] · [[escalations]]
