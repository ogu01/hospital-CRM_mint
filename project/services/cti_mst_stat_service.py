from sqlalchemy.orm import Session
from project.repositories import hospital_repository, cti_mst_stat_repository
from project.database import get_hospital_db_session
from sqlalchemy import text
from fastapi import HTTPException
from project.models.cti_mst_stat_model import CtiMstStat

def get_hospital_stat_list(db: Session, hospital_id: str):
    # 1. 메인 DB에서 병원 정보 획득
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        return []

    # 2. 해당 병원의 개별 DB 세션 연결 (h_db)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 3. 유저 쪽에서 성공한 로직 그대로 실행
        result = cti_mst_stat_repository.get_stats(h_db)
        # 리스트 내 객체를 dict로 변환하여 리턴
        return [dict(row) for row in result]
    except Exception as e:
        print(f"상담유형 데이터 조회 에러: {e}")
        return []
    finally:
        h_db.close()

# 유저 서비스와 100% 동일한 컬럼 조회 로직
def get_table_columns(db: Session, hospital_id: str):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)
    try:
        result = h_db.execute(text("SHOW COLUMNS FROM CTI_MST_STAT")).all()
        return [row[0] for row in result]
    except Exception as e:
        print(f"컬럼 조회 에러: {e}")
        return []
    finally:
        h_db.close()

def update_stat(db: Session, hospital_id: str, idx: int, stat_data: dict):
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="병원 정보를 찾을 수 없습니다.")

    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 1. 수정할 대상인 IDX 설정
        target_idx = idx

        # 2. IDX를 제외한 나머지 컬럼들로 SET 구문 생성
        update_parts = []
        for key in stat_data.keys():
            if key != "IDX":
                update_parts.append(f"`{key}` = :{key}")

        if not update_parts:
            return {"status": "success", "message": "수정할 내용이 없습니다."}

        # 3. 동적 업데이트 쿼리 실행
        sql = text(f"""
            UPDATE nascalab.CTI_MST_STAT
            SET {        ', '.join(update_parts)}
            WHERE IDX = :IDX
        """)

        # 4. 바인딩할 데이터 객체 준비 (IDX 포함)
        params = stat_data.copy()
        params["IDX"] = target_idx

        # 5. 준비된 params를 전달
        h_db.execute(sql, params)
        h_db.commit()
        return {"status": "success", "message": "수정이 완료되었습니다."}

    except Exception as e:
        h_db.rollback()
        print(f"수정 에러: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()

def register_stat(db: Session, hospital_id: str, data: dict):
    # 1. 메인 DB에서 병원 접속 정보 조회
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        return {"success": False, "message": "병원 정보를 찾을 수 없습니다."}

    # 2. 병원 원격 DB 세션 생성
    h_db = get_hospital_db_session(
        ip=hospital.HOIP, user=hospital.HOID, pw=hospital.HOPW
    )

    try:
        # 3. 직접 SQL 실행 (모델 필드명 무시)
        # 먼저 새 IDX 값을 계산합니다. (자동 증가가 안 되어 있을 경우 대비)
        max_idx_query = text("SELECT IFNULL(MAX(IDX), 0) + 1 FROM CTI_MST_STAT")
        new_idx = h_db.execute(max_idx_query).scalar()

        # 4. INSERT 문 실행
        # 컬럼명은 DB 테이블에 정의된 실제 이름(대문자 IDX, STA1 등)을 사용합니다.
        insert_query = text("""
            INSERT INTO CTI_MST_STAT (IDX, STA1, STA2, SORT1, SORT2)
            VALUES (:idx, :sta1, :sta2, :sort1, :sort2)
        """)

        h_db.execute(insert_query, {
            "idx": new_idx,
            "sta1": data.get("sta1"),
            "sta2": data.get("sta2"),
            "sort1": data.get("sort1") or 0,
            "sort2": data.get("sort2") or 0
        })

        # 5. 커밋
        h_db.commit()

        return {"success": True, "message": f"{hospital.HONM} 등록 성공!", "idx": new_idx}

    except Exception as e:
        if h_db: h_db.rollback()
        print(f"!!! SQL 직접 실행 실패: {str(e)}")
        return {"success": False, "message": f"DB 저장 실패: {str(e)}"}

    finally:
        if h_db: h_db.close()
# 만약 update와 delete도 컨트롤러에 추가하셨다면 아래 함수들도 필요합니다.
def update_hospital_tscd(db: Session, hospital_id: str, tscd: str, tscd_data: dict):
    # 1. 병원 정보 조회
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="병원 정보를 찾을 수 없습니다.")

    # 2. 병원 전용 DB 연결
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # URL의 tscd(PK1)와 Body의 TTCD(PK2) 추출
        target_tscd = tscd
        target_ttcd = tscd_data.get("TTCD")

        if not target_tscd or not target_ttcd:
            raise HTTPException(status_code=400, detail="수정에 필요한 PK(TSCD, TTCD)가 없습니다.")

        # 3. 동적 쿼리 생성
        update_parts = []
        # params에 PK 두 개를 모두 포함
        params = {"target_tscd": target_tscd, "target_ttcd": target_ttcd}

        for key, value in tscd_data.items():
            # PK인 TSCD, TTCD는 SET 대상에서 제외
            if key not in ["TSCD", "TTCD"]:
                update_parts.append(f"`{key}` = :{key}")
                params[key] = value

        if not update_parts:
            return {"status": "success", "message": "수정할 내용이 없습니다."}

        # 4. 복합키 WHERE 절 사용
        sql = text(f"""
            UPDATE CTI_TSCD
            SET {', '.join(update_parts)}
            WHERE TSCD = :target_tscd AND TTCD = :target_ttcd
        """)

        h_db.execute(sql, params)
        h_db.commit()
        return {"status": "success", "message": "수정이 완료되었습니다."}

    except Exception as e:
        if h_db: h_db.rollback()
        print(f"DB 업데이트 에러: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        h_db.close()


def delete_stat(db: Session, hospital_id: str, idx: int):
    # 1. 병원 정보 조회
    hospital = hospital_repository.get_hospital_by_code(db, hospital_id)
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")

    # 2. 해당 병원의 개별 DB 세션 연결
    h_db = get_hospital_db_session(hospital.HOIP, hospital.HOID, hospital.HOPW)

    try:
        # 3. SQL 직접 실행 (유저 서비스와 동일한 Raw SQL 방식)
        # DB 테이블의 실제 PK 컬럼명인 'IDX'를 사용하여 바인딩합니다.
        sql = text("DELETE FROM CTI_MST_STAT WHERE IDX = :idx")
        result = h_db.execute(sql, {"idx": idx})

        # 4. 물리적 반영을 위한 커밋
        h_db.commit()

        # 삭제된 데이터가 있는지 확인
        if result.rowcount == 0:
            return {"status": "fail", "message": "삭제할 데이터를 찾지 못했습니다."}

        return {"status": "success", "message": f"Stat {idx} deleted successfully"}

    except Exception as e:
        if h_db:
            h_db.rollback() # 오류 발생 시 롤백
        print(f"상담유형 삭제 중 DB 에러: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if h_db:
            h_db.close() # 세션 반드시 종료