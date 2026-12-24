from fastapi import APIRouter

# Persona 꿈 해몽 API (/persona/dream). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/dream", tags=["persona-dream"])
