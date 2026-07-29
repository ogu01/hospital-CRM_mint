from pydantic import BaseModel, Field
from typing import Optional

class TypeCreate(BaseModel):
    # 1. 필수 필드 (PK인 IDX는 자동생성이므로 제외, 보통 병원코드는 URL에서 받지만 포함 가능)
    # sta1, sta2 등은 최소한의 분류이므로 필수로 두거나, 이조차 가변적이면 Optional로 바꿉니다.
    sta1: Optional[str] = Field(None, description="대분류 (상담상태1)")
    sta2: Optional[str] = Field(None, description="중분류 (상담상태2)")

    # 2. 숫자형 필드 (정렬 순서 등)
    # DB가 INT로 기다리므로, 값이 없을 때를 대비해 기본값 0을 줍니다.
    sort1: Optional[int] = Field(0, description="대분류 정렬 순서")
    sort2: Optional[int] = Field(0, description="중분류 정렬 순서")

    # 3. 병원별 가변 필드 (NEWPT 등)
    # 이 부분이 핵심입니다. 병원에 따라 NEWPT가 없을 수도 있으니 Optional로 선언합니다.
    # user님이 NEWPT는 INT가 아니라고 하셨으니 str로 잡았습니다.
    newpt: Optional[str] = Field(None, max_length=10, description="신환여부 (병원별 가변)")
    
    # 기타 가변 컬럼이 더 있다면 아래에 추가
    use_yn: str = Field("Y", max_length=1, description="사용 여부")

    # Swagger 및 예시 데이터 설정
    class Config:
        populate_by_name = True
        alias_generator = lambda string: string.upper()
        json_schema_extra = {
            "example": {
                "sta1": "예약",
                "sta2": "신규예약",
                "sort1": 1,
                "sort2": 1,
                "newpt": "신환",
                "use_yn": "Y"
            }
        }

# 수정 시에는 모든 필드가 선택사항이 되어야 하므로 상속받아 사용 가능
class TypeUpdate(TypeCreate):
    # 수정 시에만 필요한 필드가 있다면 추가 (예: idx)
    idx: Optional[int] = None