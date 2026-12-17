# ParcelFlow
Расчёт стоимости доставки посылок и их статусы. FastAPI + JSON.

## Запуск
```bash
python -m venv .venv
source .venv/Scripts/activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
python install_hooks.py
uvicorn app:app
pytest
```

## Метрики
| Метрика | Было (v1) | Стало (v2) |
|---|---|---|
| Замечания Ruff | 21 | 0 |
| Замечания Pylint | 21 | 20 (в основном нет docstring) |
| Макс. цикломатическая сложность (radon) | 27 | 5 |
| Модулей с логикой | 1 | 5 |
| Тестов | 0 | 19 |

## CI
GitHub Actions (`.github/workflows/ci.yml`) на каждый push и PR запускает Ruff и все тесты.
