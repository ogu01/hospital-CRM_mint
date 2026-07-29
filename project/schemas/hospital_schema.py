from pydantic import BaseModel
from typing import Optional

# 공통 필드 정의 (Base)
class HospitalBase(BaseModel):
    HOCD: str
    HONM: Optional[str] = None
    HOIP: Optional[str] = None
    HOID: Optional[str] = None
    HOPW: Optional[str] = None
    HOAP: Optional[str] = None
    TIMS: Optional[str] = None
    TIME: Optional[str] = None
    NWDG: Optional[str] = None
    STAT: Optional[int] = None

# 데이터를 조회(Response)할 때 사용할 스키마
class HospitalRead(HospitalBase):
    class Config:
        from_attributes = True  # SQLAlchemy 모델 객체를 Pydantic으로 변환 허용 (자바의 ModelMapper 역할)

# 데이터를 생성(Request)할 때 사용할 스키마
class HospitalCreate(HospitalBase):
    pass