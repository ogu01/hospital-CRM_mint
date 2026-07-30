"""
포트폴리오/데모 전용 서버.

실제 운영 서비스는 병원마다 별도의 원격 MySQL에 동적으로 접속하지만,
이 데모는 DB 설치 없이 프론트엔드 화면을 그대로 체험할 수 있도록
동일한 API 응답 형태를 메모리 데이터로 흉내낸 것입니다.
(main.py/project/* 의 실제 서비스 코드는 건드리지 않습니다.)

실행: python demo_server.py  ->  http://localhost:8000
"""
from fastapi import FastAPI, Request, Body
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

app = FastAPI(title="Hospital CRM Demo")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

HOSPITALS = [
    {"HOCD": "001", "HONM": "서울행복내과", "HOIP": "192.168.0.11"},
    {"HOCD": "002", "HONM": "미소여성의원", "HOIP": "192.168.0.12"},
    {"HOCD": "003", "HONM": "튼튼정형외과", "HOIP": "192.168.0.13"},
    {"HOCD": "004", "HONM": "하나이비인후과", "HOIP": "192.168.0.14"},
    {"HOCD": "005", "HONM": "365소아청소년과", "HOIP": "192.168.0.15"},
]

USERS = {
    "001": [
        {"AGID": "agent01", "AGPW": "****", "AGNM": "김상담", "DPCD": "10", "USFL": "Y"},
        {"AGID": "agent02", "AGPW": "****", "AGNM": "이응대", "DPCD": "10", "USFL": "Y"},
        {"AGID": "agent03", "AGPW": "****", "AGNM": "박안내", "DPCD": "20", "USFL": "N"},
    ]
}

TYPES = {
    "001": [
        {"IDX": 1, "STA1": "진료예약", "STA2": "초진", "SORT1": 1, "SORT2": 1},
        {"IDX": 2, "STA1": "진료예약", "STA2": "재진", "SORT1": 1, "SORT2": 2},
        {"IDX": 3, "STA1": "검사문의", "STA2": "건강검진", "SORT1": 2, "SORT2": 1},
    ]
}

TSCD = {
    "001": [
        {"TTCD": "T1", "TSCD": "S1", "TSNM": "상담대기", "SORT": 1},
        {"TTCD": "T1", "TSCD": "S2", "TSNM": "상담중", "SORT": 2},
        {"TTCD": "T2", "TSCD": "S3", "TSNM": "후처리", "SORT": 3},
    ]
}


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/api/hospitals/")
def list_hospitals(keyword: Optional[str] = None):
    if not keyword:
        return HOSPITALS
    return [h for h in HOSPITALS if keyword in h["HONM"] or keyword in h["HOCD"]]


@app.get("/api/users/list/{hospital_id}")
def list_users(hospital_id: str):
    return USERS.get(hospital_id, [])


@app.get("/api/types/list/{hospital_id}")
def list_types(hospital_id: str):
    return TYPES.get(hospital_id, [])


@app.get("/api/tscd/list/{hospital_id}")
def list_tscd(hospital_id: str):
    return TSCD.get(hospital_id, [])


@app.post("/api/{kind}/register/{hospital_id}")
def register(kind: str, hospital_id: str, data: dict = Body(...)):
    return {"message": "Success (demo)", "data": data}


@app.put("/api/{kind}/update/{item_id}")
def update(kind: str, item_id: str, data: dict = Body(...)):
    return {"message": "Updated (demo)", "data": data}


@app.delete("/api/{kind}/delete/{hospital_id}/{item_id}")
def delete(kind: str, hospital_id: str, item_id: str):
    return {"message": "Deleted (demo)"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
