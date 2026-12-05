from fastapi import FastAPI,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError
from app.config import settings
from app.routers import auth,admin,services,slots,bookings
def create_app():
    app=FastAPI(title="SlotWise API",version="1.0.0")
    app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
    app.include_router(auth.router,prefix="/api");app.include_router(admin.router,prefix="/api");app.include_router(services.router,prefix="/api");app.include_router(slots.router,prefix="/api");app.include_router(bookings.router,prefix="/api")
    @app.get("/api/health")
    def health(): return {"status":"ok"}
    @app.exception_handler(StarletteHTTPException)
    async def http_error(request:Request,exc:StarletteHTTPException): return JSONResponse(status_code=exc.status_code,content={"detail":exc.detail},headers=exc.headers)
    @app.exception_handler(RequestValidationError)
    async def validation_error(request:Request,exc:RequestValidationError):
        errors=[{k:v for k,v in item.items() if k != "ctx"} for item in exc.errors()]
        return JSONResponse(status_code=422,content={"detail":errors})
    @app.exception_handler(Exception)
    async def internal_error(request:Request,exc:Exception):
        return JSONResponse(status_code=500,content={"detail":"Internal server error"})
    return app
app=create_app()
