---
name: reading-7
description: "Highly accurate protein structure prediction with AlphaFold"
---

# Highly accurate protein structure prediction with AlphaFold

John Jumper, Richard Evans, Alexander Pritzel, Tim Green, Michael Figurnov, Olaf Ronneberger, Kathryn Tunyasuvunakool, Russ Bates, Augustin Žídek, Anna Potapenko (2021) · https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/

PubMed Central · [[category-6]] 비교·한계 · [[concept-1]] 어텐션 · [[concept-8]] 멀티헤드 · [[concept-10]] 스케일링 · [[concept-12]] 아키텍처 깊이

## 방법
단백질 서열과 MSA, 템플릿을 입력으로 하는 심층신경망 AlphaFold를 재설계해 Evoformer와 구조 모듈로 3D 좌표를 직접 예측하고, 자가증류·마스킹 보조목표·재활용(recycling)으로 학습했다. CASP14와 최신 PDB 구조로 성능과 신뢰도를 검증했다.

## 논지
새로운 딥러닝 아키텍처와 학습 절차를 결합하면, 유사 구조가 없더라도 다수의 단백질에서 원자 수준에 가까운 정확도로 구조를 예측할 수 있고, 그 정확도는 실험 구조와 경쟁적일 정도로 높다.

## 근거 · 본문 2문단
저자들은 유사 구조가 알려지지 않은 경우에도 원자 수준 정확도로 단백질 구조를 정기적으로 예측하는 첫 계산법이라고 주장하며, CASP14에서 실험 구조와 경쟁적 정확도와 다른 방법 대비 큰 성능 향상을 보였다고 보고한다.

https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/

## 근거 · 본문 43문단
저자들은 MSA 정보가 부족해지면 정확도가 크게 하락한다고 밝히며, 특히 MSA 중앙 깊이가 약 30서열 아래로 내려가면 성능이 상당히 감소하고 복합체의 이종 접촉이 많은 단백질에서 더 약하다고 한계를 제시한다.

https://pmc.ncbi.nlm.nih.gov/articles/PMC8371605/

## 서지와 논증 관계
[[work-w3177828909]]

- [[relation-6]] · 판단 유보 · 판단 유보 → [[work-w2626778328]]
- [[relation-60]] · 판단 유보 · 판단 유보 → [[work-w3102816807]]
- [[relation-68]] · 판단 유보 · 판단 유보 → [[work-w3066373881]]

## 한계
MSA 깊이가 약 30개 서열보다 얕으면 정확도가 크게 떨어지고, 특히 복합체에서 다른 사슬과의 이종 접촉이 많아 내부 접촉이 적은 단백질에는 약하다. 따라서 단일 사슬 중심 입력과 충분한 계통정보에 의존하는 한계가 남아 있다.

[[argument]]
