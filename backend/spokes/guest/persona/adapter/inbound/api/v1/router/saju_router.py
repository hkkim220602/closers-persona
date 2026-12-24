from fastapi import APIRouter

# Persona 사주 API (/persona/saju). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/saju", tags=["persona-saju"])
