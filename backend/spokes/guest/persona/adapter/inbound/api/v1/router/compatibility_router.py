from fastapi import APIRouter

# Persona 궁합 API (/persona/compatibility). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/compatibility", tags=["persona-compatibility"])
