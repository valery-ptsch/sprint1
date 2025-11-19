-- Добавляем поле status в pereval_added
ALTER TABLE pereval_added ADD COLUMN status VARCHAR(20) DEFAULT 'new';

-- Создаем таблицу для пользователей
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    fam VARCHAR(100) NOT NULL,
    name VARCHAR(100) NOT NULL,
    otc VARCHAR(100),
    phone VARCHAR(50) NOT NULL
);

-- Улучшаем таблицу координат
CREATE TABLE IF NOT EXISTS coords (
    id SERIAL PRIMARY KEY,
    latitude DECIMAL(10, 6) NOT NULL,
    longitude DECIMAL(10, 6) NOT NULL,
    height INTEGER NOT NULL
);

-- Таблица уровней сложности
CREATE TABLE IF NOT EXISTS levels (
    id SERIAL PRIMARY KEY,
    winter VARCHAR(10),
    summer VARCHAR(10),
    autumn VARCHAR(10),
    spring VARCHAR(10)
);

-- Основная таблица перевалов с улучшенной структурой
CREATE TABLE IF NOT EXISTS perevals (
    id SERIAL PRIMARY KEY,
    beauty_title VARCHAR(255),
    title VARCHAR(255) NOT NULL,
    other_titles VARCHAR(255),
    connect TEXT,
    add_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER REFERENCES users(id),
    coords_id INTEGER REFERENCES coords(id),
    level_id INTEGER REFERENCES levels(id),
    status VARCHAR(20) DEFAULT 'new'
);

-- Таблица для изображений (храним пути к файлам, а не сами файлы)
CREATE TABLE IF NOT EXISTS images (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER REFERENCES perevals(id),
    title VARCHAR(255),
    image_path VARCHAR(500) NOT NULL
);