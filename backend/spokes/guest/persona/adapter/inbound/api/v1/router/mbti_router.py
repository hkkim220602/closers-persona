from fastapi import APIRouter

# Persona MBTI API (/persona/mbti). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/mbti", tags=["persona-mbti"])
