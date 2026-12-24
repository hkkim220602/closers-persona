from fastapi import APIRouter

# Persona 타로 API (/persona/tarot). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/tarot", tags=["persona-tarot"])
