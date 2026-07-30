# 병원 콜센터 통합 관리 시스템 (Hospital CRM)

여러 병원의 콜센터(CTI) 상담 데이터를 하나의 관리자 화면에서 조회·수정할 수 있는
**멀티테넌트 관리 도구**입니다. 병원마다 물리적으로 분리된 원격 DB를 두고 있는 환경에서,
운영자가 병원을 선택하면 그 병원의 DB에만 동적으로 접속해 상담사/상담유형/상태코드를
관리할 수 있도록 만들었습니다.

> 실무에서 만든 프로젝트를 포트폴리오용으로 재구성한 레포입니다. 실제 회사명, 운영 DB
> 접속 정보, 실제 병원/환자 데이터는 모두 제거했고, 화면 캡처는 더미 데이터로 별도 실행한
> [데모 서버](#데모-실행-db-없이)로 촬영했습니다.

## 스크린샷

| 병원 선택 | 관리 메뉴 |
|---|---|
| ![병원 목록](docs/screenshots/01_hospital_list.png) | ![관리 메뉴](docs/screenshots/02_hospital_selected.png) |

| 상담사 관리 | 상담유형 관리 |
|---|---|
| ![상담사 관리](docs/screenshots/03_user_table.png) | ![상담유형 관리](docs/screenshots/04_type_table.png) |

**더블클릭으로 셀 단위 인라인 수정**

![인라인 수정](docs/screenshots/05_edit_mode.png)

## 주요 기능

- **병원 검색/선택**: 병원명·병원코드로 검색 후 선택하면 해당 병원 데이터만 표시
- **상담사(계정) 관리**: 등록/수정/삭제, 더블클릭으로 셀 단위 인라인 수정
- **상담유형 관리(CTI_MST_STAT)** / **TSCD 상태코드 관리**: 동일한 패턴의 CRUD
- **엑셀 일괄 등록**: `.xlsx/.xls/.csv` 업로드 → 서버에서 파싱해 일괄 INSERT
- **동적 테이블 렌더링**: 프론트엔드가 API 응답의 컬럼(key)을 그대로 읽어 표를 그리므로,
  DB 컬럼이 늘어나도 프론트엔드 수정 없이 화면에 반영됨

## 기술 스택

- **Backend**: Python, FastAPI, SQLAlchemy(Core), PyMySQL, Pandas(엑셀 처리)
- **Frontend**: Vanilla JS, HTML/CSS (프레임워크 없이 DOM 직접 제어)
- **DB**: MySQL (병원별 별도 스키마/서버)
- **구조**: Controller - Service - Repository - Model 레이어 분리

## 아키텍처: 병원별 동적 DB 라우팅

이 프로젝트의 핵심은 "병원마다 DB 서버가 다르다"는 제약을 처리하는 부분입니다.

```mermaid
flowchart LR
    A[클라이언트] --> B[FastAPI 서버]
    B --> C[(메인 DB\n병원 목록 · 접속정보)]
    B -- "병원코드로 조회한\nIP/ID/PW로 커넥션 생성" --> D[(A병원 DB)]
    B -.-> E[(B병원 DB)]
    B -.-> F[(C병원 DB)]
```

1. 메인 DB의 `CTI_HOCD` 테이블에 병원별 접속 정보(IP, 계정, 비밀번호)를 저장
2. 요청이 들어오면 `hospital_id`로 해당 병원 레코드를 조회
3. `open_hospital_db()` 컨텍스트 매니저가 그 정보로 즉석에서 SQLAlchemy 엔진/세션을 생성
4. 요청 처리가 끝나면 커넥션을 정리 (매 요청마다 새 커넥션 → `pool_pre_ping`, `connect_timeout`으로 원격 접속 불안정성 방어)

이 구조 덕분에 병원이 추가돼도 메인 DB에 접속 정보 한 줄만 추가하면 코드 변경 없이
바로 관리 대상에 포함됩니다.

## 프로젝트 구조

```
main.py                        # FastAPI 앱 엔트리포인트
project/
  database.py                  # 메인 DB 세션 + 병원별 동적 DB 세션
  controllers/                 # API 라우터 (요청/응답)
  services/                    # 비즈니스 로직
  repositories/                # DB 접근 로직
  models/                      # SQLAlchemy 모델
  schemas/                     # Pydantic 스키마
static/                        # CSS, JS
templates/                     # index.html
demo_server.py                 # DB 없이 더미 데이터로 UI를 체험할 수 있는 데모 서버
```

## 실행 방법

### 1) 실제 구조로 실행 (MySQL 필요)

```bash
pip install fastapi uvicorn sqlalchemy pymysql pandas openpyxl python-dotenv
cp .env.example .env   # DB 접속 정보 입력
uvicorn main:app --reload
```

### 데모 실행 (DB 없이)

MySQL 없이 화면 구성만 빠르게 확인하고 싶다면 더미 데이터로 동작하는 데모 서버를 사용하세요.

```bash
python demo_server.py
# http://localhost:8000
```

## 기술적으로 신경 쓴 부분

- **원격 DB 커넥션 안정성**: 병원 DB가 항상 살아있다는 보장이 없어서 `pool_pre_ping`,
  `pool_recycle`, `connect_timeout`을 조합해 죽은 커넥션/응답 없는 서버로 인한 장애를 방지
- **SQL 인젝션 방어**: raw SQL을 쓰는 구간(동적 컬럼 UPDATE 등)에서도 값은 항상
  `:param` 바인딩으로 전달하고, 컬럼명만 화이트리스트 성격으로 다룸
- **컬럼 무관 프론트엔드**: 상담사/상담유형/TSCD가 컬럼 구성은 다르지만 같은 프론트엔드
  로직(동적 `<thead>`/`<tbody>` 렌더링)으로 세 화면을 모두 처리
