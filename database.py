import os
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


class DatabaseManager:
    def __init__(self):
        self.host = os.getenv('FSTR_DB_HOST', 'localhost')
        self.port = os.getenv('FSTR_DB_PORT', '5432')
        self.login = os.getenv('FSTR_DB_LOGIN', 'postgres')
        self.password = os.getenv('FSTR_DB_PASS', '1234')
        self.database = os.getenv('FSTR_DB_DATABASE', 'pereval')
        self.conn = None

    def connect(self):
        """Установка соединения с БД"""
        try:
            self.conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                user=self.login,
                password=self.password,
                database=self.database,
                cursor_factory=RealDictCursor
            )
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False

    def disconnect(self):
        """Закрытие соединения с БД"""
        if self.conn:
            self.conn.close()

    def add_pereval(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Добавление нового перевала в БД
        Возвращает словарь с результатом операции
        """
        if not self.conn:
            if not self.connect():
                return {"status": 500, "message": "Ошибка подключения к базе данных", "id": None}

        try:
            with self.conn.cursor() as cur:
                # Добавляем или находим пользователя
                user_data = data['user']
                cur.execute("""
                    INSERT INTO users (email, phone, fam, name, otc) 
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (email) DO UPDATE SET
                        phone = EXCLUDED.phone,
                        fam = EXCLUDED.fam,
                        name = EXCLUDED.name,
                        otc = EXCLUDED.otc
                    RETURNING id
                """, (
                    user_data['email'],
                    user_data.get('phone'),
                    user_data['fam'],
                    user_data['name'],
                    user_data.get('otc')
                ))
                user_id = cur.fetchone()['id']

                #  Добавляем координаты
                coords_data = data['coords']
                cur.execute("""
                    INSERT INTO coords (latitude, longitude, height)
                    VALUES (%s, %s, %s)
                    RETURNING id
                """, (
                    float(coords_data['latitude']),
                    float(coords_data['longitude']),
                    int(coords_data['height'])
                ))
                coords_id = cur.fetchone()['id']

                #  Добавляем уровни сложности
                level_data = data.get('level', {})
                cur.execute("""
                    INSERT INTO difficulty_levels (winter, summer, autumn, spring)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """, (
                    level_data.get('winter'),
                    level_data.get('summer'),
                    level_data.get('autumn'),
                    level_data.get('spring')
                ))
                level_id = cur.fetchone()['id']

                # Добавляем основной объект перевала
                cur.execute("""
                    INSERT INTO pereval_added 
                    (beauty_title, title, other_titles, connect, add_time, user_id, coords_id, level_id, raw_data)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    data.get('beauty_title'),
                    data['title'],
                    data.get('other_titles'),
                    data.get('connect'),
                    data.get('add_time'),
                    user_id,
                    coords_id,
                    level_id,
                    data  # сохраняем исходные данные для обратной совместимости
                ))
                pereval_id = cur.fetchone()['id']

                # Добавляем изображения (в реальном приложении нужно загружать файлы)
                images = data.get('images', [])
                for image in images:
                    image_url = f"placeholder/{pereval_id}/{image.get('title', 'image')}"
                    cur.execute("""
                        INSERT INTO pereval_images (pereval_id, image_url, title)
                        VALUES (%s, %s, %s)
                    """, (pereval_id, image_url, image.get('title')))

                self.conn.commit()

                return {
                    "status": 200,
                    "message": "Отправлено успешно",
                    "id": pereval_id
                }

        except Exception as e:
            self.conn.rollback()
            print(f"Database error: {e}")
            return {
                "status": 500,
                "message": f"Ошибка при выполнении операции: {str(e)}",
                "id": None
            }


