from sqlalchemy.orm import Session
from project.models.hospital_model import Hospital

def get_hospitals(db: Session, keyword: str = None):
    query = db.query(Hospital)
    if keyword:
        # HOCD 또는 HONM에 검색어가 포함된 경우 (LIKE %keyword%)
        query = query.filter(
            (Hospital.HOCD.contains(keyword)) | 
            (Hospital.HONM.contains(keyword))
        )
    return query.all()
# hospital_repository.py 내부
def get_hospital_by_code(db, hospital_id: str):
    # 이 함수가 반드시 이 이름으로 정의되어 있어야 합니다.
    return db.query(Hospital).filter(Hospital.HOCD == hospital_id).first()