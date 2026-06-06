# Сервис прогнозирования дефолта по кредитным картам

Репозиторий: [github.com/Axer-me/vnedrenie_modelei](https://github.com/Axer-me/vnedrenie_modelei)

Production-like ML-сервис для бинарной классификации дефолта клиентов кредитных карт (датасет UCI *Default of Credit Card Clients*). Проект включает обучение двух версий модели, REST API на Flask, контейнеризацию Docker и схему A/B-тестирования.

## Цели проекта

- Обучить и сохранить модели v1 (Logistic Regression) и v2 (Gradient Boosting)
- Развернуть REST API с эндпоинтами `/health` и `/predict`
- Обеспечить воспроизводимость через `requirements.txt` и Docker
- Продемонстрировать A/B-маршрутизацию между v1 и v2

## Структура репозитория

```
.
├── data/                    # Датасет UCI_Credit_Card.csv
├── models/                  # Обученные модели (.joblib) и metadata
├── src/
│   ├── api/                 # Flask-приложение
│   └── credit_default/      # Обучение, загрузка модели, признаки
├── tests/                   # Unit-тесты API и обучения
├── notebooks/               # EDA (eda.ipynb)
├── configs/                 # nginx.conf, sample_request.json
├── scripts/                 # docker-build.ps1, docker-run.ps1, docker-push.ps1
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── ARCHITECTURE.docx        # Описание архитектуры сервиса
└── AB_TEST_PLAN.docx        # План A/B-тестирования моделей v1 и v2
```

## Быстрый старт (локально)

### 1. Создание окружения

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Обучение моделей

```bash
set PYTHONPATH=.
python -m src.credit_default.train
```

После обучения в папке `models/` появятся:
- `model_v1.joblib` — Logistic Regression (контрольная группа)
- `model_v2.joblib` — Gradient Boosting (тестовая группа)
- `model_metadata.json` — метрики качества

### 3. Запуск API

```bash
set PYTHONPATH=.
python -m src.api.app
```

Сервис будет доступен на `http://localhost:5000`.

## API

### GET /health

Проверка работоспособности сервиса.

```bash
curl http://localhost:5000/health
```

**Ответ:**
```json
{
  "status": "healthy",
  "models_loaded": true,
  "available_versions": ["v1", "v2"]
}
```

### GET /schema

Список обязательных признаков для запроса `/predict`.

### POST /predict

Прогноз дефолта для одного клиента.

**Тело запроса:**
```json
{
  "client_id": "client-001",
  "model_version": "v1",
  "features": {
    "LIMIT_BAL": 20000,
    "SEX": 2,
    "EDUCATION": 2,
    "MARRIAGE": 1,
    "AGE": 24,
    "PAY_0": 2,
    "PAY_2": 2,
    "PAY_3": -1,
    "PAY_4": -1,
    "PAY_5": -2,
    "PAY_6": -2,
    "BILL_AMT1": 3913,
    "BILL_AMT2": 3102,
    "BILL_AMT3": 689,
    "BILL_AMT4": 0,
    "BILL_AMT5": 0,
    "BILL_AMT6": 0,
    "PAY_AMT1": 0,
    "PAY_AMT2": 689,
    "PAY_AMT3": 0,
    "PAY_AMT4": 0,
    "PAY_AMT5": 0,
    "PAY_AMT6": 0
  }
}
```

- `client_id` — опционально, для детерминированного A/B-разделения
- `model_version` — опционально (`v1` или `v2`), принудительный выбор модели
- `features` — обязательный набор из 23 признаков

**Ответ:**
```json
{
  "prediction": 1,
  "probability": 0.7421,
  "model_version": "v1",
  "default_label": "default"
}
```

### Примеры curl

```bash
# Health check
curl http://localhost:5000/health

# Прогноз с принудительной моделью v1 (Windows / файл запроса)
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d @configs/sample_request.json

# Linux/macOS — inline JSON
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d @configs/sample_request.json
```

## Docker

### Требования

1. Установите [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
2. Убедитесь, что обучены модели в `models/` (скрипт сборки сделает это автоматически)

### Быстрый запуск (PowerShell)

```powershell
.\scripts\docker-build.ps1   # сборка образа
.\scripts\docker-run.ps1     # запуск через docker compose
```

### Сборка и запуск вручную

```bash
docker build -t credit-default-api .
docker run -p 5000:5000 credit-default-api
```

### Docker Compose (API + nginx)

```bash
docker compose up --build -d
```

- API: `http://localhost:5000`
- Через nginx: `http://localhost:8080`

Проверка:

```bash
curl http://localhost:5000/health
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d @configs/sample_request.json
```

### Docker Hub

```powershell
.\scripts\docker-push.ps1 -DockerHubUser axerme
```

Или вручную:

```bash
docker tag credit-default-api:latest axerme/credit-default-api:latest
docker push axerme/credit-default-api:latest
```

**Опубликованный образ:** [axerme/credit-default-api](https://hub.docker.com/r/axerme/credit-default-api)

Скачать и запустить:
```bash
docker pull axerme/credit-default-api:latest
docker run -p 5000:5000 axerme/credit-default-api:latest
```

## Тестирование

```bash
set PYTHONPATH=.
pytest tests/ -v
```

## A/B-тестирование

Маршрутизация реализована в `src/api/ab_router.py`:
- по умолчанию трафик делится 50/50 между v1 и v2;
- при наличии `client_id` выбор модели детерминирован (один клиент всегда попадает в одну группу);
- параметр `AB_SPLIT_RATIO` задаёт долю трафика на v2.

Подробный план эксперимента — в файле `AB_TEST_PLAN.docx`.

## Документация

- `ARCHITECTURE.docx` — архитектурные решения, логирование, MLOps-концепты
- `AB_TEST_PLAN.docx` — постановка A/B-теста и метрики

## ONNX и production-инфраструктура (обзор)

- **ONNX-ML**: модель scikit-learn можно экспортировать через `skl2onnx` для ускорения инференса на CPU/GPU и унификации runtime.
- **uWSGI + NGINX**: uWSGI управляет воркерами Python-приложения, NGINX выступает reverse proxy, балансировщиком и точкой TLS-терминации.
- **ELK-стек**: JSON-логи API можно собирать в Elasticsearch через Filebeat/Logstash и визуализировать в Kibana.

## Лицензия

Учебный проект для курса «Внедрение моделей машинного обучения».
