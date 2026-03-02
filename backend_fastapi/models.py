from sqlalchemy import Column, String, Float, Date
from database import Base

class VisitList(Base):
    __tablename__ = "visit_list"

    vn = Column(String(20), primary_key=True, index=True)
    vstdate = Column(Date, index=True)
    hn = Column(String(9))
    name = Column(String(255))
    cid = Column(String(13))

    close_visit = Column(String(1))
    pttype = Column(String(10))
    pttypename = Column(String(100))
    department = Column(String(100))
    auth_code = Column(String(50), nullable=True)
    close_seq = Column(String(50), nullable=True)
    close_staff = Column(String(100), nullable=True)

    income = Column(Float, default=0.0)
    uc_money = Column(Float, default=0.0)
    paid_money = Column(Float, default=0.0)
    arrearage = Column(Float, default=0.0)

    outdepcode = Column(String(100), nullable=True)
    vsttime = Column(String(10))
    ovstost = Column(String(10), nullable=True)

    date = Column(String(8), nullable=True)
    endpoint = Column(String(255), nullable=True)