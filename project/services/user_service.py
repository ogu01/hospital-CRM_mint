from sqlalchemy.orm import Session
from project.repositories import user_repository, hospital_repository
from project.database import get_hospital_db_session
from project.schemas.user_schema import UserCreate
from sqlalchemy import text
import pandas as pd
from io import BytesIO
from fastapi import HTTPException


# 1. 기존 등록 로직 (유지)
def register_new_user(db: Session, user_data: UserCreate, hospital_id: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        return {"success": False, "message": "병원 정보를 찾을 수 없습니다."}

    h_db = get_hospital_db_session(
        ip=hospital.HOIP, user=hospital.HOID, pw=hospital.HOPW
    )
    try:
        existing_user = user_repository.get_user_by_agid(h_db, agid=user_data.agid)
        if existing_user:
            return {"success": False, "message": "이미 존재하는 아이디입니다."}
        user_repository.create_user(h_db, user=user_data)
        h_db.commit()
        return {"success": True, "message": f"{hospital.HONM} 등록 성공!"}
    except Exception as e:
        h_db.rollback()
        return {"success": False, "message": f"오류: {str(e)}"}
    finally:
        h_db.close()

# 2. [추가] 병원 DB의 컬럼 목록 실시간 가져오기
def get_table_columns(db: Session, hospital_id: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        # SQL 실행 후 리스트로 확실히 변환
        result = h_db.execute(text("SHOW COLUMNS FROM CTI_AGID")).all()
        return [row[0] for row in result]
    except Exception as e:
        print(f"컬럼 조회 에러: {e}") # 터미널 로그 출력
        return []
    finally:
        h_db.close()

def get_hospital_user_list(db: Session, hospital_id: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        result = h_db.execute(text("SELECT * FROM CTI_AGID")).mappings().all()
        return [dict(row) for row in result]
    except Exception as e:
        print(f"데이터 조회 에러: {e}")
        return []
    finally:
        h_db.close()

def delete_hospital_user(db: Session, hospital_id: str, agid: str):
    # 1. 병원 정보 조회
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")

    # 2. 해당 병원의 개별 DB 세션 연결 (이 부분에서 오타가 없는지 확인!)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 3. SQL 실행 (문자열 포맷팅 %s 대신 :agid 바인딩 사용 권장)
        # 만약 MySQL이라면 %s를 사용하고, 다른 DB라면 :agid 형식을 확인하세요.
        sql = text("DELETE FROM CTI_AGID WHERE AGID = :agid")
        result = h_db.execute(sql, {"agid": agid})
        h_db.commit() # 커밋을 해야 실제 반영됩니다.

        return {"status": "success", "message": f"User {agid} deleted"}
    except Exception as e:
        h_db.rollback() # 에러 발생 시 되돌리기
        print(f"DB 삭제 에러 발생: {str(e)}") # 터미널에 에러 출력
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()
def update_hospital_user(db: Session, hospital_id: str, agid: str, update_data: dict):
    # 1. 병원 정보 조회 (DB 접속 정보 획득)
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="병원 정보를 찾을 수 없습니다.")

    # 2. 해당 병원 DB 세션 연결
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 3. 동적 SQL 생성 (넘겨받은 데이터만 업데이트)
        # 자바의 MyBatis 동적 쿼리처럼 수정할 필드만 SET 절에 넣습니다.
        set_clauses = [f"{key} = :{key}" for key in update_data.keys()]
        set_string = ", ".join(set_clauses)

        if not set_string:
            return {"status": "success", "message": "수정할 데이터가 없습니다."}

        sql = text(f"UPDATE CTI_AGID SET {set_string} WHERE AGID = :target_agid")

        # 파라미터 구성
        params = {**update_data, "target_agid": agid}

        h_db.execute(sql, params)
        h_db.commit()

        return {"status": "success", "message": f"사용자 {agid} 수정 성공"}

    except Exception as e:
        h_db.rollback()
        print(f"DB 수정 에러 발생: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()

def import_hospital_user_data(db: Session, hospital_id: str, file_content: bytes):
    df = pd.read_excel(BytesIO(file_content))

    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    target_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 1. 컬럼명을 모두 강제로 문자열로 변환 (헤더 에러 방지)
        excel_columns = [str(col) for col in df.columns.tolist()]
        success_count = 0

        for _, row in df.iterrows():
            # 2. SQL 구문 조립 (컬럼명 안전하게 처리)
            col_names = ", ".join(excel_columns)
            placeholders = ", ".join([f":{col}" for col in excel_columns])

            sql = f"INSERT INTO CTI_AGID ({col_names}) VALUES ({placeholders})"

            # 3. 데이터 매핑 (숫자값을 문자열로 강제 변환)
            params = {}
            for i, col in enumerate(df.columns):
                val = row[col]
                # 빈 값은 None(NULL), 있는 값은 str()로 감싸서 문자열화
                params[excel_columns[i]] = str(val) if pd.notna(val) else None

            target_db.execute(text(sql), params)
            success_count += 1

        target_db.commit()
        return {"status": "success", "message": f"{success_count}건 등록 완료"}
    except Exception as e:
        target_db.rollback()
        # 에러 메시지를 좀 더 명확하게 찍어줍니다.
        raise HTTPException(status_code=400, detail=f"DB 반영 오류: {str(e)}")
    finally:
        target_db.close()