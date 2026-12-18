from sqlalchemy import Column, Integer, String, Float, Date
from database import Base   # 关键：共用同一个 Base

class Employee(Base):
    __tablename__ = "employee"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    department = Column(String(50))
    position = Column(String(50))
    phone = Column(String(20))
    email = Column(String(100))
    hire_date = Column(Date, nullable=True)
    salary = Column(Float)