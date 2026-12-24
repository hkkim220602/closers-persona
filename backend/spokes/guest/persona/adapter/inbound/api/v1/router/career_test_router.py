from fastapi import APIRouter

# Persona 진로 적성 검사 API (/persona/career-test). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/career-test", tags=["persona-career-test"])
