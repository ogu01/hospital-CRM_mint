from sqlalchemy import Column, String, Integer
from project.database import Base

class Hospital(Base):
    # 실제 MySQL에 있는 테이블 이름과 똑같이 적어야 합니다.
    __tablename__ = "CTI_HOCD"

    # 이미지 컬럼 정보 반영
    HOCD = Column(String(10), primary_key=True, index=True) # 병원코드 (PK)
    HONM = Column(String(100))                             # 병원이름
    HOIP = Column(String(50))                              # IP주소
    HOID = Column(String(50))                              # ID
    HOPW = Column(String(50))                              # PW
    HOAP = Column(String(50))                              # 기타코드
    TIMS = Column(String(10))                              # 시작시간
    TIME = Column(String(10))                              # 종료시간
    NWDG = Column(String(1))                               # 사용여부(Y/N)
    STAT = Column(Integer)                                 # 상태값