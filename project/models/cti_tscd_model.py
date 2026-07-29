from sqlalchemy import Column, Integer, String
from project.database import Base

class CtiTscd(Base):
    """
    TSCD(상태코드) 관리 모델
    """
    __tablename__ = "CTI_TSCD"

    # [매핑] ttcd -> 실제 DB의 'TTCD' (CHAR 20)
    ttcd = Column("TTCD", String(20), primary_key=True)
    
    # [매핑] tscd -> 실제 DB의 'TSCD' (CHAR 20)
    # 상담유형의 IDX처럼 조회가 잦은 PK이므로 index=True를 권장합니다.
    tscd = Column("TSCD", String(20), primary_key=True, index=True)
    
    # [매핑] tsnm -> 실제 DB의 'TSNM' (CHAR 100)
    tsnm = Column("TSNM", String(100))
    
    # [매핑] sort -> 실제 DB의 'SORT' (INT 11)
    sort = Column("SORT", Integer)

    def __repr__(self):
        return f"<CtiTscd(ttcd='{self.ttcd}', tscd='{self.tscd}', tsnm='{self.tsnm}')>"