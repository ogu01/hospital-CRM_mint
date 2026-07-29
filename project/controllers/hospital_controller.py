from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

# 파일 위치에 맞춰 경로 확인 (프로젝트 구조에 따라 수정 필요할 수 있음)
from project.database import get_db
from project.repositories import hospital_repository
from project.schemas.hospital_schema import HospitalRead

# 1. router 객체를 먼저 생성해야 합니다! (이 줄이 핵심)
router = APIRouter(prefix="/api/hospitals", tags=["Hospital"])

# 2. 그 다음에 @router 를 사용합니다.
@router.get("/", response_model=List[HospitalRead])
def list_hospitals(
    keyword: Optional[str] = Query(None), 
    db: Session = Depends(get_db)
):
    # repository에서 filter(Hospital.HONM.contains(keyword)) 로직 호출
    return hospital_repository.get_hospitals(db, keyword)