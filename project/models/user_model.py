# project/models/user_model.py
from sqlalchemy import Column, String
from project.database import Base  # database.py에서 만들 Base를 가져옴

class User(Base):
    __tablename__ = "CTI_AGID"

    agid = Column(String(10), primary_key=True, index=True)
    agpw = Column(String(20), nullable=False,default="1")
    agnm = Column(String(20))
    dpcd = Column(String(5))
    dpnm = Column(String(20))
    usfl = Column(String(1), default="Y")
    cti_id = Column(String(30))
    cti_pw = Column(String(30))
    cti_domain = Column(String(30))
    cti_exten = Column(String(30))
    cti_queue = Column(String(100))
    cti_admin = Column(String(1), default="Y")