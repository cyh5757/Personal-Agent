# 출처와 이용 범위

## Anthropic Knowledge Wiki

[anthropics/claude-quickstarts · managed-agents/knowledge-wiki](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/knowledge-wiki)에서 MIT 라이선스로 공개한 코드를 사용했습니다. © 2023 Anthropic. [라이선스 전문](nexus_resume/knowledge_wiki/LICENSE)을 동봉했습니다.

- [로컬 모듈](nexus_resume/knowledge_wiki/__init__.py)에 utilities.py의 fill, wiki_lint 및 연관 문자열·문서 검사 함수를 발췌했습니다. 원본 Git blob은 70005c6ab633944108bfdabb69024b4e9789accc입니다.
- [원본 지침](nexus_resume/knowledge_wiki/prompts)에서 lead, analyzer, organizer의 계획·검증·비교 규칙을 추출해 적용합니다. 사용 위치는 wiki_read.py의 guideline과 wiki_agents.py의 prompts입니다.
- 원본의 문서 연결 형식, 색인, 검토 요청, 남은 질문 구조를 학술 논문에 맞게 조정했습니다. 로컬 파일과 LangGraph 상태 그래프가 저장과 실행을 담당합니다. Anthropic의 호스팅 서비스와 별개로 동작하며 시연의 모델 호출은 OpenAI를 사용했습니다.

## 자료와 실행 구성

- [OpenAlex](https://openalex.org/)의 서지·인용·관련 연구 자료를 사용했습니다. 데이터 출처와 조회한 시점은 각 study.json에 있습니다. [OpenAlex 데이터 라이선스](https://docs.openalex.org/additional-help/faq)
- [Kim, 2020](https://doi.org/10.25024/kj.2020.60.2.242)과 [Choi & Lee, 2022](https://doi.org/10.25024/kj.2022.62.2.183)의 저작권 및 각 논문 발행 당시의 이용 조건을 존중합니다. [Korea Journal](https://www.accesson.kr/kj/) 원문은 제공처에서 열 수 있습니다. 독해용 PDF와 원문 캐시는 이 배포본에 포함하지 않았습니다.
- 주 사례에는 [Wiegreffe & Pinter](https://aclanthology.org/D19-1002/), [Jain & Wallace](https://aclanthology.org/N19-1357/), [Bibal 외](https://aclanthology.org/2022.acl-long.269/), [Luong 외](https://aclanthology.org/D15-1166/)의 논문을 사용했습니다. 원문은 ACL Anthology의 발행처 링크로 제공하며 PDF를 재배포하지 않습니다.
- [LangChain Deep Agents](https://github.com/langchain-ai/deepagents), [LangGraph](https://github.com/langchain-ai/langgraph), [LangChain OpenAI](https://github.com/langchain-ai/langchain), [pypdf](https://github.com/py-pdf/pypdf)와 certifi는 새 실행에 사용하는 설치 의존성입니다. 각 패키지의 라이선스가 적용됩니다.

- v4의 판본별 저자·출처·연결 주소는 [위키 목차](demo/wiki/_index.md)와 [원문 현황](demo/index.html#coverage)에 있습니다. 각 논문의 권리는 해당 저자와 권리자에게 있습니다.
- Windows 번들에는 [Python](https://www.python.org/), [pypdfium2](https://github.com/pypdfium2-team/pypdfium2), PDFium과 의존 패키지의 실행 파일이 포함됩니다. CPython 고지는 engine/LICENSE.txt, 각 라이브러리의 고지는 engine/packages의 dist-info 디렉터리, PDFium 고지는 pypdfium2의 licenses/BUILD_LICENSES에 있습니다. [빌드 기록](REBUILD.md)과 [휠 검증값](engine/windows-wheels.lock)을 제공합니다.
- [NeurIPS 기준 논문](https://arxiv.org/abs/1706.03762), [추가 독해 논문](https://arxiv.org/abs/1711.02132), [첨부 대조 논문](https://arxiv.org/abs/2008.07772)은 각 저자의 공개판을 분석했습니다. 분석 결과에는 공개 식별자와 원문 위치가 포함됩니다.
