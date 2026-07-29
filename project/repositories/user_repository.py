from sqlalchemy.orm import Session
from project.models.user_model import User
from project.schemas.user_schema import UserCreate

# 1. 사용자 생성 (Insert) - 자바의 repo.save(entity)
def create_user(db: Session, user: UserCreate):
    # Schema(DTO) 데이터를 Entity로 변환합니다.
    # **user.dict()는 자바의 ModelMapper나 Builder와 비슷하게
    # DTO의 필드들을 Entity 필드에 쏙 넣어주는 문법입니다.
    db_user = User(**user.dict())

    db.add(db_user)      # 영속성 컨텍스트에 추가 (em.persist)
    db.commit()          # DB에 반영 (commit)
    db.refresh(db_user)  # DB에 들어간 최신 데이터로 객체 갱신
    return db_user

# 2. 사용자 단건 조회 (Select) - 자바의 repo.findById(id)
def get_user_by_agid(db: Session, agid: str):
    return db.query(User).filter(User.agid == agid).first()

# 3. 사용자 전체 목록 조회 - 자바의 repo.findAll()
def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()