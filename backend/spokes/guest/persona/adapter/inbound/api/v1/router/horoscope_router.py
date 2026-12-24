from fastapi import APIRouter

# Persona 별자리 운세 API (/persona/horoscope). 기능별 엔드포인트는 이 라우터에 추가한다.
router = APIRouter(prefix="/persona/horoscope", tags=["persona-horoscope"])
