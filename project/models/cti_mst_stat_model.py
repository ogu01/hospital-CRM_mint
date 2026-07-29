from sqlalchemy import Column, Integer, String
from project.database import Base

class CtiMstStat(Base):
    __tablename__ = "CTI_MST_STAT"

    # [수정] 스크린샷에 'IDX'라고 되어 있으므로 반드시 똑같이 맞춰야 합니다!
    IDX = Column("IDX", Integer, primary_key=True, index=True) 
    STA1 = Column("STA1", String(100))
    STA2 = Column("STA2", String(100))
    SORT1 = Column("SORT1", Integer)
    SORT2 = Column("SORT2", Integer)