from fastapi import APIRouter

# Persona 자기 탐구 API (/persona/self-discovery). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/self-discovery", tags=["persona-self-discovery"])
