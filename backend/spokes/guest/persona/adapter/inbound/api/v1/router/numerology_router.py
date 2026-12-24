from fastapi import APIRouter

# Persona 수비학 API (/persona/numerology). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/numerology", tags=["persona-numerology"])
