# HR Goals Assistant / HR Goals Assistant

AI-powered local-first MVP for employee goal evaluation and generation.

Локальный MVP на базе AI для оценки и генерации целей сотрудников.

---

## 1. Project Overview / Обзор проекта

**EN**

HR Goals Assistant is an API-first module for performance management. It evaluates employee goals against SMART criteria, rewrites weak goals, generates role-aligned goals from internal documents, analyzes a portfolio of goals, detects duplicates, and builds a lightweight manager dashboard.

This project was built as a local-first hackathon MVP:
- no PostgreSQL required;
- no migrations required;
- no external frontend required;
- JSON seed files are used as the synthetic dataset;
- Swagger is the main demo interface.

**RU**

HR Goals Assistant — это API-first модуль для управления эффективностью. Он оценивает цели сотрудников по SMART-критериям, переформулирует слабые цели, генерирует цели по роли и внутренним документам, анализирует портфель целей, определяет дубли и строит лёгкий дашборд для руководителя.

Проект собран как локальный MVP для хакатона:
- без обязательного PostgreSQL;
- без миграций;
- без отдельного фронтенда;
- с JSON seed-файлами в качестве синтетического датасета;
- со Swagger как основной демо-точкой входа.

---

## 2. Main Features / Основные возможности

**EN**

- Evaluate a single goal against SMART criteria
- Rewrite weak goals into stronger SMART goals
- Generate 3–5 role-aligned goals using synthetic internal documents
- Attach source document references to generated goals
- Batch-evaluate multiple goals
- Analyze goal portfolio quality
- Detect duplicate or overlapping goals
- Build a lightweight department dashboard
- Run fully locally in demo mode

**RU**

- Оценка одной цели по SMART-критериям
- Переформулировка слабых целей в более сильные SMART-цели
- Генерация 3–5 целей по роли на основе синтетических внутренних документов
- Привязка сгенерированных целей к документам-источникам
- Пакетная оценка нескольких целей
- Анализ качества портфеля целей
- Поиск дублирующихся или пересекающихся целей
- Построение лёгкого дашборда по подразделениям
- Полноценная локальная работа в демо-режиме

---

## 3. Architecture / Архитектура

```text
src/
├── presentation/          # FastAPI routes and API schemas
├── application/           # Use cases, DTOs, interfaces
├── domain/                # Business logic, value objects, services
└── infrastructure/        # Config, mock adapters, repositories, retrieval, seeds, DI
```

**EN**

The project follows a clean layered architecture:
- **presentation** — FastAPI routes and request/response schemas;
- **application** — use cases and interfaces;
- **domain** — business rules and evaluation logic;
- **infrastructure** — concrete adapters, seed data, retrieval, DI wiring.

**RU**

Проект следует чистой слоистой архитектуре:
- **presentation** — маршруты FastAPI и API-схемы;
- **application** — use case'ы и интерфейсы;
- **domain** — бизнес-правила и логика оценки;
- **infrastructure** — конкретные адаптеры, seed-данные, retrieval и DI.

---

## 4. Tech Stack / Технологии

**EN**

- Python 3.11+
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- Local JSON seeds
- Mock LLM adapter
- Keyword-based retrieval

**RU**

- Python 3.11+
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- Локальные JSON seed-файлы
- Mock LLM adapter
- Keyword-based retrieval

---

## 5. Quick Start / Быстрый старт

### 5.1 Create virtual environment / Создание виртуального окружения

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
python -m pip install --upgrade pip
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 5.2 Install dependencies / Установка зависимостей

```bash
pip install -r requirements.txt
```

### 5.3 Prepare environment file / Подготовка env-файла

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

### 5.4 Run the API / Запуск API

**Windows PowerShell**

```powershell
$env:PYTHONPATH='.'
uvicorn src.main:app --reload
```

**macOS / Linux**

```bash
PYTHONPATH=. uvicorn src.main:app --reload
```

Open Swagger:

```text
http://127.0.0.1:8000/docs
```

---

## 6. Available Endpoints / Доступные эндпоинты

| Method | Path | EN | RU |
|---|---|---|---|
| GET | `/api/v1/health` | Liveness check | Проверка, что сервис запущен |
| GET | `/api/v1/readiness` | Readiness check | Проверка готовности сервиса |
| POST | `/api/v1/goals/evaluate` | Evaluate one goal | Оценить одну цель |
| POST | `/api/v1/goals/generate` | Generate 3–5 goals | Сгенерировать 3–5 целей |
| POST | `/api/v1/goals/batch-evaluate` | Batch-evaluate goals | Пакетно оценить цели |
| GET | `/api/v1/goals/dashboard` | Manager dashboard | Дашборд руководителя |

---

## 7. Example Requests / Примеры запросов

### 7.1 Evaluate one goal / Оценка одной цели

```json
{
  "goal_text": "Улучшить производительность системы",
  "position": "Бэкенд-разработчик",
  "department": "IT",
  "quarter": "Q2",
  "year": 2026
}
```

### 7.2 Generate goals / Генерация целей

```json
{
  "employee_id": "emp-001",
  "position": "Бэкенд-разработчик",
  "department": "IT",
  "quarter": "Q2",
  "year": 2026,
  "quarter_priorities": ["снижение затрат", "цифровизация"],
  "manager_goals": ["Сократить среднее время решения инцидентов на 20%"]
}
```

### 7.3 Batch evaluate / Пакетная оценка

```json
{
  "employee_id": "123",
  "position": "Бэкенд-разработчик",
  "department": "IT",
  "quarter": "Q2",
  "year": 2026,
  "goals": [
    "Улучшить производительность системы",
    "Увеличить покрытие тестами до 80% до конца Q2 2026",
    "Сократить среднее время решения P1-инцидентов на 20% до конца Q2 2026"
  ]
}
```

---

## 8. Seed Data / Seed-данные

**EN**

The MVP uses synthetic local JSON data stored in:
- `src/infrastructure/seeds/documents.json`
- `src/infrastructure/seeds/employees.json`
- `src/infrastructure/seeds/vocabulary.json`

**RU**

MVP использует синтетические локальные JSON-данные, которые хранятся в:
- `src/infrastructure/seeds/documents.json`
- `src/infrastructure/seeds/employees.json`
- `src/infrastructure/seeds/vocabulary.json`

---

## 9. Notes for Reviewers / Комментарий для жюри и ревьюеров

**EN**

This MVP intentionally uses:
- synthetic data;
- local JSON-backed repositories;
- a mock LLM adapter;
- keyword retrieval.

The goal is to provide a stable, fully local, demo-ready architecture. Production adapters for a real LLM endpoint, database, or vector search can be added later without changing the domain logic.

**RU**

Этот MVP намеренно использует:
- синтетические данные;
- локальные JSON-backed репозитории;
- mock LLM adapter;
- keyword retrieval.

Цель такого подхода — дать стабильную, полностью локальную, удобную для демо архитектуру. В дальнейшем можно подключить production-адаптеры для реального LLM endpoint, базы данных или vector search без изменения доменной логики.

---

## 10. Running Tests / Запуск тестов

**Windows PowerShell**

```powershell
$env:PYTHONPATH='.'
pytest tests -v
```

**macOS / Linux**

```bash
PYTHONPATH=. pytest tests -v
```

---

## 11. Project Cleanup Before Submission / Что удалить перед отправкой

**EN**

You can safely remove:
- `.venv/`
- `.pytest_cache/`
- `__pycache__/`
- `.coverage`
- `htmlcov/`
- `dist/`
- `build/`
- `requirements.lock.txt` (if not used)

**RU**

Перед отправкой можно безопасно удалить:
- `.venv/`
- `.pytest_cache/`
- `__pycache__/`
- `.coverage`
- `htmlcov/`
- `dist/`
- `build/`
- `requirements.lock.txt` (если он не используется)

---

## 12. Submission Checklist / Чек-лист перед отправкой

**EN**

- API starts without errors
- Swagger is available at `/docs`
- `evaluate`, `generate`, `batch-evaluate`, and `dashboard` work
- `.env.example` exists
- README is up to date
- No secrets or private tokens are committed
- Temporary files are removed

**RU**

- API запускается без ошибок
- Swagger доступен по `/docs`
- `evaluate`, `generate`, `batch-evaluate` и `dashboard` работают
- `.env.example` присутствует
- README актуален
- В проекте нет секретов и приватных токенов
- Временные и служебные файлы удалены

---

## 13. License / Лицензия

**EN**

This repository is intended for hackathon/demo use unless otherwise specified.

**RU**

Этот репозиторий предназначен для использования в рамках хакатона и демо, если не указано иное.
