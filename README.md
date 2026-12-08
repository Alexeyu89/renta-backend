# Рентачка — Backend

Серверная часть учебного сайта аренды автомобилей: **FastAPI + SQLite**.

Обслуживает React-фронтенд из репозитория [Alexeyu89/renta](https://github.com/Alexeyu89/renta): авторизацию, каталог машин, брони и админ-проверки.

**Живой API:** https://alexeyu89.alwaysdata.net  
**Swagger:** https://alexeyu89.alwaysdata.net/docs

> **Авторство.** Бэкенд написан автором проекта вручную. Фронтенд написан ИИ-ассистентом.

## Стек

- Python 3.13
- FastAPI 0.162
- Uvicorn 0.54
- Pydantic 2.14
- SQLite через стандартный `sqlite3`, без ORM

## Запуск

```bash
cd C:\Users\Алексей\Desktop\backend

# вариант 1: готовое окружение
..\python-backend\.venv\Scripts\python.exe -m uvicorn main:app --reload

# вариант 2: своё окружение
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Сервер: `http://127.0.0.1:8000`

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Каталог: `http://127.0.0.1:8000/api/cars`

База `car_database.db` должна лежать рядом с `main.py`: путь к ней относительный.

## Деплой на Alwaysdata

Текущий хостинг: **Alwaysdata Free**, сайт `https://alexeyu89.alwaysdata.net`.

- Python 3.13, виртуальное окружение `/home/alexeyu89/venv`;
- приложение в `/home/alexeyu89/renta-backend`;
- тип сайта: **Python WSGI**;
- WSGI-файл `wsgi.py` оборачивает FastAPI через `a2wsgi`;
- SQLite лежит на постоянном диске и не пропадает при перезапуске.

## Деплой на Render

В репозитории есть `render.yaml` — готовый Blueprint для бесплатного веб-сервиса.

1. Создать аккаунт на [render.com](https://render.com) через GitHub.
2. **New → Blueprint**, выбрать репозиторий `renta-backend`.
3. Render прочитает `render.yaml` и создаст сервис `renta-api`.
4. После сборки API будет доступен по адресу вида `https://renta-api.onrender.com`.
5. Проверить `https://renta-api.onrender.com/docs`.

Особенности бесплатного тарифа:

- сервис засыпает после 15 минут без запросов, первый запрос после сна занимает около минуты;
- файловая система временная: изменения в `car_database.db` могут пропасть после перезапуска или нового деплоя;
- база из репозитория служит стартовыми демо-данными.

## Демо-доступ

```text
email:    admin@renta.local
password: 123456
is_admin: 1
```

## Эндпоинты

| Метод | Путь | Доступ | Назначение |
| --- | --- | --- | --- |
| `POST` | `/api/auth/login` | все | вход, возвращает токен |
| `POST` | `/api/auth/registration` | все | регистрация |
| `GET` | `/api/admin/check` | админ | проверка админ-токена |
| `GET` | `/api/cars` | все | список машин |
| `POST` | `/api/cars` | админ | добавить машину |
| `PUT` | `/api/cars/{car_id}` | админ | изменить машину |
| `DELETE` | `/api/cars/{car_id}` | админ | удалить машину |
| `GET` | `/api/bookings?user_email=...` | все | брони пользователя |
| `POST` | `/api/bookings` | все | создать бронь |
| `DELETE` | `/api/bookings/{id}` | пользователь с токеном | отменить бронь |
| `GET` | `/api/admin/bookings` | админ | все брони с названием машины |
| `DELETE` | `/api/admin/bookings/{id}` | админ | отменить любую бронь |

Защищённые маршруты ждут заголовок:

```http
Authorization: Bearer <token>
```

Токены хранятся в памяти процесса `TOKENS`. После перезапуска сервера все токены становятся недействительными — нужно войти заново.

## База данных

Файл `car_database.db`, таблицы:

**`users`**

| Поле | Тип | Примечание |
| --- | --- | --- |
| `id` | INTEGER | первичный ключ |
| `name` | TEXT | имя |
| `email` | TEXT | логин |
| `password` | TEXT | пароль в открытом виде (учебный проект) |
| `is_admin` | INTEGER | `1` — администратор |

**`cars`**

| Поле | Тип |
| --- | --- |
| `id` | INTEGER |
| `name`, `tag`, `gearbox`, `color`, `shape`, `description` | TEXT |
| `price_per_day`, `seats`, `power` | INTEGER |

**`bron`**

| Поле | Тип | Примечание |
| --- | --- | --- |
| `id` | INTEGER | первичный ключ |
| `user_email` | TEXT | чья бронь |
| `car_id` | INTEGER | ссылка на `cars.id` |
| `date_from`, `date_to` | TEXT | даты в ISO (`YYYY-MM-DD`) |
| `days` | INTEGER | количество дней |
| `total` | INTEGER | сумма, ₽ |
| `status` | TEXT | по умолчанию `confirmed` |
| `created_at` | TEXT | время создания |

## Структура

```text
backend/
├── main.py             # всё приложение: модели, маршруты, проверка токена
├── car_database.db     # SQLite-база
├── requirements.txt    # зависимости
├── .gitignore
└── README.md
```

## Ограничения учебной версии

Это не продакшен. Перед публичным запуском нужно:

- хешировать пароли (`bcrypt`/`argon2`) вместо открытого текста;
- проверять владельца брони при отмене;
- ограничить CORS доменом фронтенда;
- добавить срок жизни токена;
- ограничить попытки входа.

---

Автор: [Alexeyu89](https://github.com/Alexeyu89)
