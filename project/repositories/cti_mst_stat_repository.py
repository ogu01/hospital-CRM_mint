from sqlalchemy.orm import Session
from project.models.cti_mst_stat_model import CtiMstStat
from sqlalchemy import text

# 전체 목록 조회 (repo.findAll)
def get_stats(db: Session):
    """
    방법 1: ORM 방식 (모델 정의가 완벽할 때)
    return db.query(CtiMstStat).order_by(CtiMstStat.stat_index.asc()).all()
    """
    
    # 방법 2: Raw SQL 방식 (가장 안전함)
    sql = text("SELECT * FROM CTI_MST_STAT ORDER BY IDX ASC")
    return db.execute(sql).mappings().all()