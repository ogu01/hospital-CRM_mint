from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from project.database import get_db
from project.services import cti_tscd_service
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Body, Query
# [중요] 프리픽스를 /api/tscd로 설정하여 프론트엔드 config와 맞춥니다.
router = APIRouter(prefix="/api/tscd", tags=["TSCD"])

@router.get("/list/{hospital_id}")
def get_tscd_list_endpoint(hospital_id: str, db: Session = Depends(get_db)):
    """TSCD 전체 목록 조회"""
    return cti_tscd_service.get_hospital_tscd_list(db, hospital_id=hospital_id)

@router.post("/register/{hospital_id}")
def register_tscd_endpoint(hospital_id: str, data: Dict[str, Any], db: Session = Depends(get_db)):
    """신규 TSCD 등록"""
    result = cti_tscd_service.register_tscd(db, hospital_id, data)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message", "등록에 실패했습니다."))
    return {"message": "Success", "data": result}

@router.put("/update/{tscd}") # 1. URL에서 수정할 대상의 PK(tscd)를 받습니다.
def update_tscd_endpoint(
    tscd: str,                        # 2. URL 경로의 {tscd}를 읽습니다.
    hospital_id: str = Query(...),    # 3. 쿼리 파라미터에서 hospital_id를 읽습니다.
    data: Dict[str, Any] = Body(...), # 4. 수정할 내용(Body)을 읽습니다.
    db: Session = Depends(get_db)
):
    # 서비스로 tscd(PK)와 hospital_id, data를 모두 넘겨줍니다.
    result = cti_tscd_service.update_hospital_tscd(db, hospital_id, data)
    if not result:
        raise HTTPException(status_code=404, detail="수정할 대상을 찾을 수 없습니다.")
    return {"message": "Updated", "data": result}

@router.delete("/delete/{hospital_id}/{tscd}")
def delete_tscd_endpoint(hospital_id: str, tscd: str, db: Session = Depends(get_db)):
    """TSCD 삭제 (0번 인덱스도 처리 가능하도록 설계)"""
    result = cti_tscd_service.delete_tscd(db, hospital_id, tscd)
    
    if result.get("status") == "fail":
        raise HTTPException(status_code=404, detail=result.get("message"))
        
    return {"message": "Deleted"}