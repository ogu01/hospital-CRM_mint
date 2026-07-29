from fastapi import APIRouter, Depends, HTTPException, Body, Query  # 🚨 Query와 Body를 추가하여 에러를 방지합니다!
from sqlalchemy.orm import Session
from project.database import get_db
from project.services import cti_mst_stat_service
from typing import Dict, Any

# [중요] 이 변수 이름이 반드시 'router'여야 main.py에서 에러가 안 납니다!
router = APIRouter(prefix="/api/types", tags=["ConsultType"])

@router.get("/columns/{hospital_id}")
def get_columns_endpoint(hospital_id: str, db: Session = Depends(get_db)):
    return cti_mst_stat_service.get_table_columns(db, hospital_id=hospital_id)

@router.get("/list/{hospital_id}")
def get_stat_list_endpoint(hospital_id: str, db: Session = Depends(get_db)):
    return cti_mst_stat_service.get_hospital_stat_list(db, hospital_id=hospital_id)

# --- [추가] 등록 엔드포인트 ---
@router.post("/register/{hospital_id}")
def register_stat_endpoint(
    hospital_id: str, 
    data: Dict[str, Any] = Body(...),  # 🔄 등록할 때도 안전하게 유저 방식처럼 Body(...)를 명시합니다.
    db: Session = Depends(get_db)
):
    # 프론트에서 보낸 hospital_id와 body 데이터를 서비스로 전달
    result = cti_mst_stat_service.register_stat(db, hospital_id, data)
    if not result:
        raise HTTPException(status_code=400, detail="등록에 실패했습니다.")
    return {"message": "Success", "data": result}

# --- [추가] 수정 엔드포인트 ---
@router.put("/update/{idx}")
def update_stat_endpoint(
    idx: int, 
    hospital_id: str = Query(...),      # 🟢 유저 방식과 일치시킴 (?hospital_id=... 읽기)
    data: Dict[str, Any] = Body(...),    # 🟢 유저 방식과 일치시킴 (대문자 Object 통째로 받아내기)
    db: Session = Depends(get_db)
):
    # 컨트롤러 입구가 뚫렸으니 이제 서비스 단으로 데이터가 안전하게 전달됩니다.
    result = cti_mst_stat_service.update_stat(db, hospital_id, idx, data)
    
    if not result:
        raise HTTPException(status_code=404, detail="수정할 대상을 찾을 수 없습니다.")
        
    return {"message": "Updated", "data": result}

# --- [추가] 삭제 엔드포인트 ---
@router.delete("/delete/{hospital_id}/{idx}")
def delete_stat_endpoint(hospital_id: str, idx: int, db: Session = Depends(get_db)):
    success = cti_mst_stat_service.delete_stat(db, hospital_id, idx)
    if not success:
        raise HTTPException(status_code=404, detail="삭제 실패: 대상을 찾을 수 없습니다.")
    return {"message": "Deleted"}