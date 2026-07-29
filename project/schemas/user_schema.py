from pydantic import BaseModel, Field
from typing import Optional

# 자바의 UserRequestDTO 역할
class UserCreate(BaseModel):
    # 1. 필수 입력 필드 (DB의 Not Null과 매칭)
    agid: str = Field(..., min_length=2, max_length=10, description="상담사 아이디")
    agpw: str = Field(..., min_length=1, max_length=20, description="상담사 비밀번호")
    agnm: str = Field(..., description="상담사 이름")

    # 2. 선택 입력 필드 (Optional 처리)
    # 병원마다 입력받는 게 다르므로, 안 들어와도 에러가 안 나게 None을 기본값으로 줍니다.
    dpcd: Optional[str] = Field(None, max_length=5, description="부서코드")
    dpnm: Optional[str] = Field(None, max_length=20, description="부서명")
    usfl: str = Field("Y", max_length=1, description="사용여부(Y/N)")
    
    # 3. CTI 관련 설정 (병원 설정에 따라 다름)
    cti_id: Optional[str] = None
    cti_pw: Optional[str] = None
    cti_domain: Optional[str] = None
    cti_exten: Optional[str] = None
    cti_queue: Optional[str] = None
    cti_admin: str = Field("N", max_length=1)

    # 자바의 @Builder처럼 예시 데이터를 정의해두면 Swagger 문서가 예쁘게 나옵니다.
    class Config:
        json_schema_extra = {
            "example": {
                "agid": "test01",
                "agpw": "1234",
                "agnm": "홍길동",
                "dpcd": "1001",
                "usfl": "Y"
            }
        }