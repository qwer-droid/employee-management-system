import logging

from sqlalchemy.orm import Session
from models import Employee
from app.schemas.schemas import EmployeeCreate, EmployeeUpdate
from typing import Optional

# 模块级 logger，名字会显示为 app.crud.crud，方便在日志里一眼看出是谁写的
logger = logging.getLogger(__name__)


# 1. 新增员工
def create_employee(db: Session, emp: EmployeeCreate) -> Employee:
    db_emp = Employee(**emp.model_dump())
    db.add(db_emp)
    try:
        db.commit()
    except Exception:
        # 提交失败必须回滚，否则这个会话会卡在"脏"状态，后续所有操作都报错
        db.rollback()
        logger.exception("新增员工失败，已回滚 | name=%s", emp.name)
        raise
    db.refresh(db_emp)
    logger.info("新增员工成功 | id=%s name=%s department=%s",
                db_emp.id, db_emp.name, db_emp.department)
    return db_emp

# 2. 根据ID查询员工
def get_employee_by_id(db: Session, emp_id: int) -> Optional[Employee]:
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if emp is None:
        logger.info("查询员工不存在 | id=%s", emp_id)
    return emp


# 3. 分页+条件筛选查询员工列表
def get_employee_list(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    name: Optional[str] = None,
    department: Optional[str] = None,
    salary_min: Optional[float] = None,
    salary_max: Optional[float] = None
):
    query = db.query(Employee)

    # 动态拼接条件
    if name:
        query = query.filter(Employee.name.like(f"%{name}%"))
    if department:
        query = query.filter(Employee.department == department)
    if salary_min is not None:
        query = query.filter(Employee.salary >= salary_min)
    if salary_max is not None:
        query = query.filter(Employee.salary <= salary_max)

    # 计算总数
    total = query.count()
    total_pages = (total + page_size - 1) // page_size

    # 分页查询
    offset = (page - 1) * page_size
    emp_list = query.offset(offset).limit(page_size).all()

    logger.info(
        "查询员工列表 | page=%s size=%s name=%s dept=%s salary=[%s,%s] -> 命中%s条",
        page, page_size, name, department, salary_min, salary_max, total,
    )
    return emp_list, total, total_pages


# 4. 更新员工信息
def update_employee(db: Session, emp_id: int, emp: EmployeeUpdate) -> Optional[Employee]:
    db_emp = get_employee_by_id(db, emp_id)
    if not db_emp:
        return None

    # 只更新前端真正传过来的字段
    update_data = emp.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_emp, key, value)

    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("更新员工失败，已回滚 | id=%s fields=%s", emp_id, list(update_data))
        raise
    db.refresh(db_emp)
    logger.info("更新员工成功 | id=%s 改了字段=%s", emp_id, list(update_data))
    return db_emp


# 5. 删除员工
def delete_employee(db: Session, emp_id: int) -> bool:
    db_emp = get_employee_by_id(db, emp_id)
    if not db_emp:
        return False

    name = db_emp.name
    db.delete(db_emp)
    try:
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("删除员工失败，已回滚 | id=%s", emp_id)
        raise
    logger.info("删除员工成功 | id=%s name=%s", emp_id, name)
    return True
