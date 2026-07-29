from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from project.database import engine, Base
from project.models import user_model, hospital_model,cti_mst_stat_model  # 엔티티들 로드
from project.controllers import user_controller, hospital_controller,cti_mst_stat_controller
from fastapi.middleware.cors import CORSMiddleware
from project.controllers import cti_tscd_controller



app = FastAPI()

# 1. DB 테이블 생성 (Spring의 ddl-auto: update와 유사)
# 우리 서버 DB(nascalab)에 필요한 테이블들을 자동으로 만듭니다.
Base.metadata.create_all(bind=engine)

# 2. 정적 파일(JS, CSS) 및 템플릿(HTML) 설정
# static 폴더 안의 파일들을 /static 경로로 접근 가능하게 함
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 3. 컨트롤러(Router) 연결
# 각 기능별로 분리된 API들을 메인 앱에 등록합니다.
app.include_router(user_controller.router)
app.include_router(hospital_controller.router)
app.include_router(cti_mst_stat_controller.router)
app.include_router(cti_tscd_controller.router)

# CORS 설정 추가
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 모든 곳에서 접속 허용 (테스트용)
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, OPTIONS 등을 모두 허용
    allow_headers=["*"],
)

# 4. 화면(HTML) 접속 엔드포인트
# 사용자가 브라우저에서 서버 주소만 치고 들어왔을 때 보여줄 화면
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request, 
        name="index.html"
    )

# 5. 서버 상태 체크 API
@app.get("/health")
async def health_check():
    return {"status": "running", "message": "NASCALAB HIS Server is Active"}

# main.py 상단에 추가
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Incoming request: {request.method} {request.url}") # 모든 요청을 터미널에 강제 출력
    response = await call_next(request)
    return response