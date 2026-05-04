# Pharmacy service (FastAPI + SQLite)

Апи для управления аптеками, лекарствами, лекарствами в аптеках их ценами. Также есть возможность подобрать дешевый аналог по действующему веществу.

Для всех запросов на изменение используется авторизация. Все запросы на чтение доступны без нее

## Запуск сервиса

Для MacOs Linux
```bash
cd /path/to/pharmacy_service
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Можно открыть в браузере и покидать запросы: **http://127.0.0.1:8000/docs** (Swagger).


Для Windows
```
cd C:\path\to\pharmacy_service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Запуск тестов

С активированным venv:

```bash
python3 -m venv env
pip install -r requirements.txt
source ./env/bin/activate
pytest
```

`tests/conftest.py` выставляет `TESTING=1` до импорта приложения и подключает SQLite in-memory (см. [`app/database.py`](app/database.py)).

## Линтер

```bash
pip install pylint
pylint app > pylint.txt
```

## Автор

Вруцкая Елена Вячеславовна
