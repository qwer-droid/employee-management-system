from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from app.schemas.schemas import EmployeeCreate, EmployeeUpdate
from app.crud.crud import (
    create_employee,
    get_employee_by_id,
    get_employee_list,
    update_employee,
    delete_employee
)

# 路由实例，统一前缀和标签
router = APIRouter(prefix="/employees", tags=["员工管理"])


# 1. 新增员工
@router.post("", summary="新增员工")
def add_employee(emp: EmployeeCreate, db: Session = Depends(get_db)):
    result = create_employee(db, emp)
    return {"code": 200, "message": "新增成功", "data": result}


# 2. 分页+条件筛选列表
@router.get("", summary="分页查询员工列表")
def list_employees(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页条数"),
    name: Optional[str] = Query(None, description="姓名模糊搜索"),
    department: Optional[str] = Query(None, description="部门精确匹配"),
    salary_min: Optional[float] = Query(None, description="最低薪资"),
    salary_max: Optional[float] = Query(None, description="最高薪资"),
    db: Session = Depends(get_db)
):
    emp_list, total, total_pages = get_employee_list(
        db, page, page_size, name, department, salary_min, salary_max
    )
    return {
        "code": 200,
        "data": {
            "list": emp_list,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages
        }
    }


# 3. 根据ID查询单条
@router.get("/{emp_id}", summary="根据ID查询员工")
def get_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = get_employee_by_id(db, emp_id)
    if not emp:
        raise HTTPException(status_code=404, detail="员工不存在")
    return {"code": 200, "data": emp}

# 4. 更新员工信息
@router.put("/{emp_id}", summary="更新员工信息")
def modify_employee(emp_id: int, emp: EmployeeUpdate, db: Session = Depends(get_db)):
    result = update_employee(db, emp_id, emp)
    if not result:
        raise HTTPException(status_code=404, detail="员工不存在")
    return {"code": 200, "message": "更新成功", "data": result}


# 5. 删除员工
@router.delete("/{emp_id}", summary="删除员工")
def remove_employee(emp_id: int, db: Session = Depends(get_db)):
    success = delete_employee(db, emp_id)
    if not success:
        raise HTTPException(status_code=404, detail="员工不存在")
    return {"code": 200, "message": "删除成功"}
