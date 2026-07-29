from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from project.database import get_db
from project.schemas.user_schema import UserCreate
from project.services import user_service
from fastapi import Body, Query
from typing import Dict, Any
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException


router = APIRouter(prefix="/api/users", tags=["User"])

# 1. 신규 유저 등록
@router.post("/register/{hospital_id}")
def create_user_endpoint(hospital_id: str, user_data: UserCreate, db: Session = Depends(get_db)):
    return user_service.register_new_user(db, user_data=user_data, hospital_id=hospital_id)

# 2. 병원 DB 컬럼 조회
@router.get("/columns/{hospital_id}")
def get_columns_endpoint(hospital_id: str, db: Session = Depends(get_db)):
    return user_service.get_table_columns(db, hospital_id=hospital_id)

# 3. 병원 DB 유저 목록 조회
@router.get("/list/{hospital_id}")
def get_user_list_endpoint(hospital_id: str, db: Session = Depends(get_db)):
    return user_service.get_hospital_user_list(db, hospital_id=hospital_id)

# 유저 삭제 (DELETE /api/users/delete/044/test)
@router.delete("/delete/{hospital_id}/{agid}")
def delete_user_endpoint(hospital_id: str, agid: str, db: Session = Depends(get_db)):
    print(f"삭제 요청 수신: 병원={hospital_id}, ID={agid}")
    # 서비스에 구현된 삭제 로직을 호출합니다.
    return user_service.delete_hospital_user(db, hospital_id, agid)


# 4. 유저 정보 수정 (기존에 있던 모든 /update 관련 중복 코드를 삭제하고 이것만 남기세요)
@router.put("/update/{agid}")  # 실제 주소: /api/users/update/{agid}
async def update_user(
    agid: str, 
    hospital_id: str = Query(...),   # URL 뒤의 ?hospital_id=... 를 읽음
    update_data: dict = Body(...),    # JSON 바디를 읽음
    db: Session = Depends(get_db)
):
    print(f"매핑 성공! AGID: {agid}, 병원: {hospital_id}") # 이 로그가 찍혀야 합니다.
    return user_service.update_hospital_user(db, hospital_id, agid, update_data)


@router.post("/import-excel/{hospital_id}")
async def import_excel_endpoint(
    hospital_id: str, 
    file: UploadFile = File(...),   # MultipartFile file과 동일
    db: Session = Depends(get_db)
):
    # 1. 파일 확장자 체크
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="엑셀 또는 CSV 파일만 가능합니다.")
    
    # 2. 파일 읽기
    contents = await file.read()
    
    # 3. 서비스 호출 (중복 시 에러 발생하는 Strict 로직)
    return user_service.import_hospital_user_data(db, hospital_id, contents)