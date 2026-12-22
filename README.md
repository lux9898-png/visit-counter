# Visit Counter

Небольшой сервис на FastAPI с хранением данных в Redis. Каждый запрос к `GET /` увеличивает общий счётчик посещений. Redis выполняет увеличение одной командой INCR, поэтому параллельные запросы не теряют обновления.

| Эндпоинт | Что делает |
|---|---|
| `GET /` | Из браузера открывает страницу со счётчиком, из `curl` возвращает JSON `{"message": "Welcome!", "visits": N}`. Каждый такой запрос увеличивает счётчик |
| `GET /health` | Проверяет соединение с Redis командой PING. Возвращает `{"status": "ok"}` или HTTP 503, если Redis недоступен |
| `GET /docs` | Swagger UI (встроен в FastAPI) |

## Что понадобится

- Docker Desktop (Windows, macOS) или Docker Engine с Compose v2 (Linux). В Windows Docker Desktop должен быть запущен.
- Git, чтобы опубликовать проект на GitHub.

Python на компьютере для запуска в Docker не нужен.

## Запуск в Docker

### Windows (PowerShell)

Откройте PowerShell в папке проекта, где лежит `docker-compose.yml`.

```powershell
docker info
docker compose version

# Необязательный шаг: без файла .env используются значения по умолчанию
if (-not (Test-Path .env)) { Copy-Item .env.example .env }

docker compose config --quiet
docker compose up --build -d --wait
```

Проверка. В PowerShell нужно писать именно `curl.exe`, потому что `curl` без `.exe` там является псевдонимом другой команды:

```powershell
curl.exe -fsS http://localhost:8000/
curl.exe -fsS http://localhost:8000/
curl.exe -fsS http://localhost:8000/health
```

### Linux, macOS и WSL (bash)

```bash
[ -e .env ] || cp .env.example .env
docker compose config --quiet
docker compose up --build -d --wait

curl -fsS http://localhost:8000/; echo
curl -fsS http://localhost:8000/; echo
curl -fsS http://localhost:8000/health; echo
```

Во втором запросе число `visits` должно стать на единицу больше.

Страница со счётчиком: <http://localhost:8000/>. Документация API: <http://localhost:8000/docs>.

Порт на компьютере задаёт `APP_PORT` в `.env` (по умолчанию 8000). Если вы его меняете, замените порт и в командах выше. Внутри контейнера сервис всегда слушает 8000, и Docker проверяет здоровье именно по этому порту.

## Остановка и данные

```
docker compose down       # остановить, счётчик сохранится в томе Docker
docker compose down -v    # остановить и удалить данные, счётчик обнулится
```

Повторный запуск без пересборки: `docker compose up -d --wait`.

## Запуск без Docker (необязательно)

Нужен установленный Python 3.12 или новее и работающий Redis на `localhost:6379`. Значение `REDIS_URL` из `.env.example` указывает на хост `redis`, который существует только внутри Compose, поэтому его нужно переопределить.

PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:REDIS_URL = "redis://localhost:6379/0"
uvicorn main:app --reload
```

В bash: `source .venv/bin/activate` и `REDIS_URL=redis://localhost:6379/0 uvicorn main:app --reload`.

Переменные из `.env` читаются через `python-dotenv` (`from dotenv import load_dotenv`, а ставится пакет как `pip install python-dotenv`). Уже заданные в системе переменные имеют приоритет над файлом.

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `APP_PORT` | `8000` | Порт на компьютере, на который пробрасывается сервис |
| `REDIS_URL` | `redis://redis:6379/0` | Адрес Redis |

Файл `.env` попадает в `.gitignore` и `.dockerignore` и в репозиторий не загружается. В репозитории хранится только `.env.example`.

## Структура проекта

| Файл | Назначение |
|---|---|
| `main.py` | Приложение FastAPI |
| `index.html` | Страница со счётчиком |
| `requirements.txt` | Зависимости с закреплёнными версиями |
| `Dockerfile` | Образ сервиса (пользователь без прав root) |
| `docker-compose.yml` | Запуск сервиса и Redis, healthcheck обоих контейнеров |
| `.env.example` | Пример настроек |
| `.gitignore`, `.dockerignore`, `.gitattributes` | Исключения для Git и Docker, окончания строк |
| `.github/workflows/ci.yml` | Сборка и проверка в GitHub Actions |
| `smoke_test.py` | Проверка запущенного сервиса по HTTP |

## Публикация на GitHub

Создайте на GitHub пустой репозиторий без README. Замените `USERNAME` своим логином.

```
git init -b main
git add .
git status --short
```

В списке должны быть `.github/workflows/ci.yml` и `.env.example`, а `.env` быть не должно. Если Git запускается впервые, укажите имя и почту: `git config user.name "Имя"` и `git config user.email "почта"`.

```
git commit -m "Add Visit Counter API, Compose and CI"
git remote add origin https://github.com/USERNAME/visit-counter.git
git push -u origin main
```

После отправки откройте вкладку Actions в репозитории и проверьте результат сборки. Docker на компьютере для публикации не нужен.

## Как работает CI

После push или открытия Pull Request GitHub Actions проверяет конфигурацию Compose, собирает образ, запускает оба контейнера и ждёт, пока пройдут их healthcheck. Затем `smoke_test.py` проверяет HTTP-ответы, а в конце тестовые контейнеры и том удаляются. Локальные данные при этом не затрагиваются.
