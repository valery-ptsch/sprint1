from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from database import DatabaseManager
import uvicorn

app = FastAPI(title="Pereval API", description="API для добавления данных о перевалах")


# Модели данных для валидации
class UserModel(BaseModel):
    email: str
    fam: str
    name: str
    otc: Optional[str] = None
    phone: Optional[str] = None


class CoordsModel(BaseModel):
    latitude: str
    longitude: str
    height: str


class LevelModel(BaseModel):
    winter: Optional[str] = None
    summer: Optional[str] = None
    autumn: Optional[str] = None
    spring: Optional[str] = None


class ImageModel(BaseModel):
    data: str  # В реальном приложении это может быть base64 или путь к файлу
    title: str


class PerevalModel(BaseModel):
    beauty_title: Optional[str] = None
    title: str
    other_titles: Optional[str] = None
    connect: Optional[str] = None
    add_time: str
    user: UserModel
    coords: CoordsModel
    level: LevelModel
    images: List[ImageModel] = []

    @validator('title')
    def title_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Название перевала не может быть пустым')
        return v

    @validator('user')
    def validate_user(cls, v):
        if not v.email or not v.fam or not v.name:
            raise ValueError('Пользователь должен содержать email, фамилию и имя')
        return v


class ResponseModel(BaseModel):
    status: int
    message: Optional[str] = None
    id: Optional[int] = None


@app.post("/submitData", response_model=ResponseModel)
async def submit_data(pereval: PerevalModel):
    """
    Метод для добавления данных о перевале
    """
    db = DatabaseManager()

    try:
        # Преобразуем Pydantic модель в словарь
        pereval_dict = pereval.dict()

        # Валидация обязательных полей
        if not pereval_dict.get('title'):
            return ResponseModel(
                status=400,
                message="Отсутствует обязательное поле: title",
                id=None
            )

        if not pereval_dict.get('user', {}).get('email'):
            return ResponseModel(
                status=400,
                message="Отсутствует обязательное поле: user.email",
                id=None
            )

        # Добавляем данные в БД
        result = db.add_pereval(pereval_dict)
        return ResponseModel(**result)

    except Exception as e:
        return ResponseModel(
            status=500,
            message=f"Внутренняя ошибка сервера: {str(e)}",
            id=None
        )
    finally:
        db.disconnect()


@app.get("/")
async def root():
    return {"message": "Pereval API работает"}


@app.get("/health")
async def health_check():
    db = DatabaseManager()
    is_connected = db.connect()
    db.disconnect()

    return {
        "status": "healthy" if is_connected else "unhealthy",
        "database": "connected" if is_connected else "disconnected"
    }


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)