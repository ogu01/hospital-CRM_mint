import os
from contextlib import contextmanager
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

load_dotenv()

# 1. 메인 DB 접속 설정 (.env 파일에서 값을 읽어옵니다)
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "hospital_db")
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# pool_pre_ping=True: 쿼리 실행 전 연결이 살아있는지 확인 (강력 추천)
# pool_recycle=300: 5분마다 연결을 재생성하여 MySQL 타임아웃 방지
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. 메인 DB 세션 주입 함수
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 3. 병원 DB 동적 접속 함수
def get_hospital_db_session(ip, user, pw):
    # f-string을 사용하여 동적으로 URL 생성
    DATABASE_URL = f"mysql+pymysql://{user}:{pw}@{ip}:3306/{DB_NAME}"

    # [중요] 원격지 DB일수록 연결이 불안정하므로 pre_ping과 recycle 옵션이 필수입니다.
    h_engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        connect_args={"connect_timeout": 10} # 접속 시도 타임아웃 설정 (10초)
    )
    H_SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=h_engine)

    return H_SessionLocal()

# 4. 병원 DB 세션을 열고, 블록이 끝나면 자동으로 닫아주는 헬퍼
# 각 서비스 함수마다 반복되던 "h_db = get_hospital_db_session(...) ... finally: h_db.close()"
# 보일러플레이트를 대신합니다. (동작은 기존과 동일 - hospital이 None이면 기존과 똑같이 에러 발생)
@contextmanager
def open_hospital_db(hospital):
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        yield h_db
    finally:
        h_db.close()