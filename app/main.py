import logging
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.cors import CORSMiddleware

from database import engine, Base
from models import Employee  # noqa: F401  必须导入，否则 Employee 不会注册到 metadata
from app.logging_config import setup_logging
from app.routers.routers import router as employee_router

#日志必须在其他初始化之前配好
setup_logging()
logger = logging.getLogger("app")
access_logger = logging.getLogger("app.access")

# 自动创建数据表（必须在创建 app 之前执行）
Base.metadata.create_all(bind=engine)

# 创建应用
app = FastAPI(title="员工管理系统", version="1.0")


# ===================== 访问日志中间件 =====================
# 每个请求进来记一条，走的时候再记一条（含状态码和耗时）
@app.middleware("http")
async def access_log_middleware(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        cost = (time.perf_counter() - start) * 1000
        access_logger.exception(
            "%s %s -> 未捕获异常 (%.1fms)", request.method, request.url.path, cost
        )
        raise
    cost = (time.perf_counter() - start) * 1000
    level = logging.WARNING if response.status_code >= 400 else logging.INFO
    access_logger.log(
        level,
        "%s %s%s -> %s (%.1fms)",
        request.method,
        request.url.path,
        f"?{request.url.query}" if request.url.query else "",
        response.status_code,
        cost,
    )
    return response


# 跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(employee_router)


# ===================== 全局异常处理 =====================
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0]
    msg = f"{first_error['loc'][-1]}: {first_error['msg']}"
    logger.warning(
        "参数校验失败 | %s %s | %s", request.method, request.url.path, msg
    )
    return JSONResponse(
        status_code=400,
        content={"code": 400, "message": f"参数错误 - {msg}"}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # logger.exception 会把完整堆栈打进日志文件，这是排查线上问题的关键
    logger.exception("服务器内部错误 | %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "服务器内部错误"}
    )


# 健康检查
@app.get("/health", summary="健康检查")
def health_check():
    return {"code": 200, "message": "服务运行正常"}
