from sqlalchemy.orm import Session
from project.models.cti_mst_stat_model import CtiMstStat
from sqlalchemy import text

# 1. 단건 조회 (repo.findById)
def get_stat_by_id(db: Session, stat_index: int):
    # 모델의 stat_index가 DB의 IDX와 매핑되어 있어야 합니다.
    return db.query(CtiMstStat).filter(CtiMstStat.stat_index == stat_index).first()

# 2. 전체 목록 조회 (repo.findAll)
def get_stats(db: Session):
    """
    방법 1: ORM 방식 (모델 정의가 완벽할 때)
    return db.query(CtiMstStat).order_by(CtiMstStat.stat_index.asc()).all()
    """

    # 방법 2: Raw SQL 방식 (가장 안전함)
    # 스크린샷에서 확인한 'nascalab' 스키마와 'IDX' 컬럼명을 직접 사용합니다.
    sql = text("SELECT * FROM nascalab.CTI_MST_STAT ORDER BY IDX ASC")
    return db.execute(sql).mappings().all()