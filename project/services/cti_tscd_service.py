from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from project.repositories import hospital_repository, cti_tscd_repository
from project.database import get_hospital_db_session

# 1. 목록 조회
def get_hospital_tscd_list(db: Session, hospital_id: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        return []

    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        # 레파지토리에 정의된 Raw SQL 로직 호출
        result = cti_tscd_repository.get_tscd_list(h_db)
        return [dict(row) for row in result]
    except Exception as e:
        print(f"TSCD 데이터 조회 에러: {e}")
        return []
    finally:
        h_db.close()

# 2. 신규 등록 (Raw SQL 방식)
def register_tscd(db: Session, hospital_id: str, data: dict):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        return {"success": False, "message": "병원 정보를 찾을 수 없습니다."}

    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        # 상담유형과 동일하게 실제 DB 컬럼명(대문자) 사용
        insert_query = text("""
            INSERT INTO CTI_TSCD (TTCD, TSCD, TSNM, SORT)
            VALUES (:ttcd, :tscd, :tsnm, :sort)
        """)

        h_db.execute(insert_query, {
            "ttcd": data.get("ttcd") or data.get("TTCD"), # 양방향 방어
            "tscd": data.get("tscd") or data.get("TSCD"),
            "tsnm": data.get("tsnm") or data.get("TSNM"),
            "sort": data.get("sort") or data.get("SORT") or 0
        })
        h_db.commit()
        return {"success": True, "message": f"TSCD {data.get('TSCD')} 등록 성공!"}
    except Exception as e:
        if h_db: h_db.rollback()
        return {"success": False, "message": f"DB 저장 실패: {str(e)}"}
    finally:
        h_db.close()

# 3. 수정 (동적 컬럼 업데이트 방식)
def update_hospital_tscd(db: Session, hospital_id: str, tscd_data: dict):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        target_tscd = tscd_data.get("TSCD")
        if not target_tscd:
            raise HTTPException(status_code=400, detail="수정할 TSCD 값이 없습니다.")

        # 상담유형 로직을 따라 동적 SET 구문 생성
        update_parts = []
        for key in tscd_data.keys():
            if key not in ["TSCD", "TTCD"]:  # PK는 수정 대상에서 제외
                update_parts.append(f"`{key}` = :{key}")

        if not update_parts:
            return {"status": "success", "message": "수정할 내용이 없습니다."}

        sql = text(f"""
            UPDATE CTI_TSCD
            SET {', '.join(update_parts)}
            WHERE TSCD = :TSCD
        """)

        h_db.execute(sql, tscd_data)
        h_db.commit()
        return {"status": "success", "message": "수정이 완료되었습니다."}
    except Exception as e:
        if h_db: h_db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()

# 4. 삭제 (Raw SQL 방식)
def delete_tscd(db: Session, hospital_id: str, tscd: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        sql = text("DELETE FROM CTI_TSCD WHERE TSCD = :tscd")
        result = h_db.execute(sql, {"tscd": tscd})
        h_db.commit()

        if result.rowcount == 0:
            return {"status": "fail", "message": "삭제할 데이터를 찾지 못했습니다."}

        return {"status": "success", "message": f"TSCD {tscd} 삭제 완료"}
    except Exception as e:
        if h_db: h_db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()