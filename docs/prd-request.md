# 작업 요청: PRD와 구조 문서 작성

`docs/prd.md`와 `docs/architecture.md`를 만든다. 이후 개발은 이 저장소의 문서만 보고 한다.
KOS(`~/Laze/Document/KOS/`) 파일은 읽기만 하고 고치지 않는다.

## 먼저 전부 읽을 것

`~/Laze/Document/KOS/` 아래

- `essays/trading-supporter-problem-definition.md`: 문제, 지표, 1차 범위
- `essays/trading-supporter-requirements.md`: 요구사항
- `essays/trading-supporter-architecture.md`: 구조, 기술, 고른 이유, 확인할 것
- `concepts/_media/trading-supporter-architecture.excalidraw.md`: 전체 연결 그림
- `projects/trading-supporter.md`: 「목표」 「완료 조건」 「서사 / 의사결정 기록」
- `system/diagram-standard.md`: 그림의 글꼴, 색, 배치 규격

이 저장소

- `docs/sources.md`: 시세를 실제로 호출해 본 결과와 제약

## 해당 기능을 쓸 때 읽을 것

`~/Laze/Document/KOS/concepts/` 아래

- 과거 결과 계산: `look-ahead-bias-backtest.md`, `intrabar-ambiguity-daily-bar.md`, `unfillable-price-backtest.md`, `adjusted-price-backtest.md`, `survivorship-bias-backtest.md`, `backtest-overfitting-multiple-testing.md`
- 한국 시장 규칙: `kr-price-limit-vi-circuit-breaker.md`, `kr-tick-size-transaction-tax.md`, `kr-short-selling-ban-periods.md`
- 지표: `moving-average-crossover-macd.md`, `rsi-relative-strength-index.md`, `bollinger-bands.md`
- 매매 기록과 성과: `trade-journal-record-model.md`, `trade-setup-plan-review-chain.md`, `trade-journal-performance-metrics.md`

## 내용이 서로 다를 때

- 같은 문서 안에서는 날짜가 늦은 절이 우선한다. 2026-10 결정은 2026-12 결정과 겹치지 않는 것만 유효하다.
- 문제와 범위는 problem-definition, 기능은 requirements, 구조·기술·시세 출처는 architecture가 우선한다.
- 그래도 어긋나거나 정해지지 않은 것은 임의로 정하지 말고 나에게 묻는다.

## 과거 결과를 계산할 때 지킬 것

PRD에 요구사항으로 넣는다.

- 산 가격은 신호가 나온 뒤의 가격으로 한다.
- 손절가와 익절가가 같은 날 둘 다 닿으면 손절로 계산하고, 그런 거래가 몇 건인지 보여 준다.
- 상한가로 끝난 종목은 그 종가에 산 것으로 치지 않는다.
- 분할을 반영한 가격만 쓰고, 반영하지 않은 가격과 섞지 않는다.
- 규칙의 과거 결과는 한 기간이 아니라 여러 기간으로 나눠 보여 준다.

## 진행 순서

1. 다 읽은 뒤, 문서끼리 어긋나는 것과 개발하려면 정해야 하는데 비어 있는 것을 목록으로 보여 준다.
2. 그 목록을 한 번에 하나씩 묻는다. 선택지와 추천, 추천 이유를 함께 준다. 아래는 반드시 포함한다.
   - 1차 개발 순서와, 가장 먼저 쓰기 시작할 버전에 들어갈 기능
   - 맥 앱, 폰 앱, Kafka, 3만 명 부하 시험을 각각 언제 만들지
   - project 「완료 조건」의 포트폴리오 부분(공개된 전략 재현)을 PRD에 넣을지. 2026-12-19에 문제를 다시 정의하기 전에 쓴 내용이다
   - 로그인 방식. 10월에는 Nginx 앞단 인증, 12월에는 「사용자」 부분이 로그인을 맡는다고 돼 있다
   - 처음 쓸 알림 채널, 처음 넣을 규칙 템플릿
   - 내가 산 뒤 주식이 분할됐을 때 매매 기록의 수량과 단가를 어떻게 맞출지
   - 상장폐지 종목이 과거 결과에서 빠지는 한계를 화면에 어떻게 알릴지
3. 답을 모두 반영해 `docs/prd.md`를 쓴다.
4. `docs/architecture.md`와 `docs/diagrams/`의 그림을 만든다.
5. 원본과 한 항목씩 대조해 빠진 결정이 없는지 확인하고, 빠졌거나 바꾼 것을 알려 준다.

## docs/prd.md에 있어야 할 것

- 문제, 사용자, 지표 3개와 각각의 계산식
- 1차에 넣는 것, 2차로 미루는 것, 만들지 않는 것
- 기능마다: 요구사항 번호, 사용자가 하는 일, 입력과 출력, 처리 규칙, 예외와 빈 데이터 처리, 확인할 수 있는 완료 기준
- 화면마다: 보여 줄 항목, 할 수 있는 동작, 데이터가 없을 때와 오류일 때의 모습, 맥·브라우저와 폰의 차이
- 규칙의 형식: 조건식, 묶음, 버전, 충돌 경고, 준수 판정. 실제 규칙 예시를 넣는다
- 계산 정의: 지표, 평단(FIFO·LIFO·가중평균), 수익률, 환율, 수수료와 세금, 과거 결과. 숫자를 넣은 계산 예시를 넣는다
- 저장할 데이터의 항목과 서로의 관계
- 성능, 보안, 백업, 장애 때 동작의 기준
- 개발 순서: 큰 단계마다 이름, 들어가는 요구사항 번호, 끝났다고 판단할 기준
- 개발 중 확인할 것과, 결과에 따라 달라지는 결정

## docs/architecture.md에 있어야 할 것

- 핵심 특성 3개, 나눈 부분, 실행 단위 4개, 전체 연결 그림
- 기술마다 고른 것, 이유, 버린 선택지, 감수할 단점, 다시 검토할 조건
- 장 마감 뒤 판정, 장중 알림, 규칙을 바꾼 직후, 맥이 꺼졌다 켜진 뒤의 처리 순서
- 시세 출처별로 지킬 것과 제약. 자세한 측정값은 `docs/sources.md`를 가리킨다

## 그림

내가 Obsidian에서 직접 고칠 수 있게 Excalidraw로 그린다. Mermaid는 쓰지 않는다.

- `docs/diagrams/`에 그림마다 파일 하나로 둔다. 형식은 Obsidian Excalidraw 플러그인의 `.excalidraw.md`이고, 그림 데이터는 압축하지 않은 `json` 블록으로 저장한다.
- 전체 연결 그림은 새로 그리지 않는다. KOS의 `trading-supporter-architecture.excalidraw.md`를 `docs/diagrams/architecture.excalidraw.md`로 복사하고, 바뀐 결정만 고친다.
- 새로 그릴 것: 저장할 데이터의 관계, 위 처리 순서 4가지.
- 글꼴, 색, 배치는 KOS의 `system/diagram-standard.md` 1~6절을 따른다.
- 문서에는 `![[diagrams/architecture.excalidraw]]`처럼 넣는다. 그림을 못 여는 곳에서도 읽을 수 있게 같은 내용을 글로도 적는다.
- 그림을 만든 뒤 내가 Obsidian에서 열어 확인할 수 있게 파일 목록을 알려 준다.
- 내가 고친 그림은 덮어쓰지 않는다. 고치기 전에 파일을 다시 읽고, 바꿀 요소만 바꾼다.

## 쓰는 방식

- 「적절히」 「빠르게」처럼 확인할 수 없는 말을 쓰지 않는다. 내가 정하지 않은 숫자는 「가정」으로 표시한다.
- KOS 문서를 링크로 넘기지 말고, 필요한 내용을 이 저장소 문서 안에 적는다.
- 코드는 아직 만들지 않는다.
