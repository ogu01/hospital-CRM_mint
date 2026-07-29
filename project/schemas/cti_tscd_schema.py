from pydantic import BaseModel, Field
from typing import Optional

class TscdCreate(BaseModel):
    # 1. 필수 필드 (상담유형처럼 소문자로 필드명 정의)
    # TTCD와 TSCD는 스키마의 핵심 PK 및 필수 분류이므로 str로 선언합니다.
    ttcd: str = Field(..., max_length=20, description="병원 코드 / CTI 탑 코드 (CHAR)")
    tscd: str = Field(..., max_length=30, description="상태 코드 (VARCHAR)")

    # 2. 선택형 및 숫자 필드 (상담유형의 sta1, sort1 방식과 동일)
    # TSNM이 누락될 가능성을 대비해 Optional로 처리합니다.
    tsnm: Optional[str] = Field(None, max_length=100, description="상태 코드명 (VARCHAR)")
    
    # DB가 INT로 기다리므로, 값이 없을 때를 대비해 기본값 0을 줍니다.
    sort: Optional[int] = Field(0, description="정렬 순서 (INT)")

    # Swagger 및 예시 데이터 설정 (상담유형과 규격 통일)
    class Config:
        json_schema_extra = {
            "example": {
                "ttcd": "126",
                "tscd": "BUSY",
                "tsnm": "바쁨",
                "sort": 1
            }
        }

# 수정 시에는 필요한 필드만 선택해서 수정할 수 있도록 상속 또는 BaseModel 기반 선언
class TscdUpdate(BaseModel):
    # 수정 창에서 TSNM이나 SORT만 골라서 바꿀 수 있으므로 모두 Optional 처리합니다.
    tsnm: Optional[str] = Field(None, description="수정할 상태 코드명")
    sort: Optional[int] = Field(0, description="수정할 정렬 순서")
    
    # 만약 화면에서 복합키(ttcd, tscd) 자체도 수정이 가능하게 열어두었다면 아래 주석을 해제하세요.
    ttcd: Optional[str] = Field(None, description="수정할  코드")
    tscd: Optional[str] = Field(None, description="수정할 상태 코드")

class TscdResponse(TscdCreate):
    # ORM 객체(SQLAlchemy 등)를 Pydantic 모델로 변환할 수 있게 허용
    class Config:
        from_attributes = True