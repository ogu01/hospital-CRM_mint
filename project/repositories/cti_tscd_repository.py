from sqlalchemy.orm import Session
from project.models.cti_tscd_model import CtiTscd
from sqlalchemy import text

# 전체 목록 조회
def get_tscd_list(db: Session):
    """
    방법 1: ORM 방식
    return db.query(CtiTscd).order_by(CtiTscd.sort.asc(), CtiTscd.tscd.asc()).all()
    """
    
    # 방법 2: Raw SQL 방식 (가장 확실하고 안전함)
    # 스크린샷에서 확인한 컬럼명들을 사용하여 정렬까지 포함합니다.
    sql = text("SELECT TTCD, TSCD, TSNM, SORT FROM CTI_TSCD ORDER BY TTCD ASC, SORT ASC")
    
    # .mappings().all()을 사용하여 딕셔너리 형태로 반환 (JSON 변환에 유리)
    return db.execute(sql).mappings().all()