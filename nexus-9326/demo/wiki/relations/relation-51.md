---
name: relation-51
description: "판단 유보 · 판단 유보 · 색인 #14 → #7"
---

# 판단 유보 · 판단 유보 · 색인 #14 → #7

비교 대상으로 고른 이유 · 직접 인용

두 발췌는 서로 다른 질문을 다룬다. SOURCE는 attention weights와 예측 설명 가능성에 대한 일반적 주장과 한계를 제시하지만, TARGET은 ADR 추출 모델의 성능 및 오류 분석만 제시한다. attention을 설명으로 볼 수 있는지, 또는 이에 대한 직접 반박·조건부 검증을 TARGET이 다루지 않으므로 관계를 특정할 근거가 없다.

## 논증을 제시한 글 · [[reading-13]]
Attention is not Explanation

주의 분포가 예측의 의미 있는 설명이 아니며, 표준 attention 모듈은 설명으로 취급하면 안 된다는 주장이다. 또한 대체 heatmap으로 같은 예측이 가능하므로, 특정 예측이 특정 attention 방식 때문에 나왔다고 결론내릴 수 없다고 본다.

3543쪽 · https://aclanthology.org/N19-1357.pdf#page=1

## 비교 대상 · [[reading-7]]
Pharmacovigilance from social media: mining adverse drug reaction mentions using sequence labeling with word embedding cluster features

주어진 발췌는 ADR 추출 성능과 오류 원인을 다루며, word cluster features의 개선 효과와 더 긴 문맥 및 sentiment analysis features가 향후 오류를 줄일 수 있다는 점을 말한다.

본문 4문단 · https://pmc.ncbi.nlm.nih.gov/articles/PMC4457113/

## 최초 제안과 이견 · 판단 유보
두 문헌은 모두 모델 성능이나 해석 가능성에 대한 논의를 담지만, 하나는 attention 가중치의 설명성에 대한 주장이고 다른 하나는 ADR 추출 오류 완화 방안에 관한 주장으로 같은 질문에 대한 직접 비교가 아니다. 따라서 정합한 지점이 없어 관계를 특정할 수 없다.

제시된 두 인용문은 서로 다른 질문을 다룹니다. 첫 번째는 attention 가중치가 예측의 설명이 되는지에 대한 일반 주장이고, 두 번째는 ADR 추출 성능을 높이기 위한 특징 설계 결과입니다. 두 번째 문헌은 attention 해석 가능성에 대한 입장을 말하지 않으며, 첫 번째 문헌의 전제를 직접 반박하거나 보완하는 대상도 아닙니다. 따라서 이 짝은 같은 논점으로 정합적으로 연결되지 않아 관계 판정은 불가합니다.

## 독립 검토
TARGET은 ADR 추출 성능과 특징 분석만 제시하며 attention 설명성이나 그 반박을 다루지 않아, 제안된 직접 대응을 확인할 수 없다.

## 남은 반론
SOURCE의 주장은 attention 설명성에 대한 일반론이고 TARGET은 전혀 다른 과제의 결과이므로, 두 발췌만으로 attention 가중치의 설명 가능성이라는 동일한 테스트 가능한 전제를 비교할 수 없다.

[[argument]] · [[escalations]]
