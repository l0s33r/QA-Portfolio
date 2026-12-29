[English](README.md) · **Русский** · [Портфолио за 5 минут: проверяемые QA/SQL кейсы](REVIEW.ru.md)

# QA Engineer Portfolio — тестирование и автоматизация

![QA Portfolio](assets/qa-portfolio.svg)

Инженерное портфолио QA: ручное и исследовательское тестирование, автоматизация Python/Pytest, REST API, Playwright UI, SQL, анализ логов, CI/CD и оценка качества релиза. Используются публичные демо и синтетические одноразовые стенды, не реальные клиентские данные.

## Что смотреть в первую очередь

| Раздел | Артефакты |
|---|---|
| Риски, контракт, проверка релиза | [Quality Lab](14_Quality_Lab) |
| API, конкурентность, идемпотентность, транзакции | [Тесты API](14_Quality_Lab/tests/test_api.py) |
| UI ↔ HTTP ↔ БД, негативные сценарии | [UI-тесты](14_Quality_Lab/tests/test_ui.py) |
| SQL-оракулы и проверка результатов | [Ожидания SQL](04_SQL/Expected_Results.json) |
| Баг-репорты и доказательства | [Дефекты](02_Bug_Reports), [артефакты](13_Evidence), [отчёты](Reports) |

## Локальный Quality Lab

Детерминированный стенд бронирования остатков: изолированная SQLite, реальный локальный HTTP и браузер. Тестируются права доступа, граничные значения, неправильный формат данных, повторный запрос, конкурентная покупка последней единицы, откат транзакции, устаревшие остатки и отображение реальной ошибки. Независимая JSON Schema и SQL-оракул; отчёт GO/NO-GO на основе JUnit.

```sh
git clone https://github.com/l0s33r/QA-Portfolio.git
cd QA-Portfolio/14_Quality_Lab
python -m venv .venv
# активируйте виртуальное окружение (Python 3.12)
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests --artifact-dir=test-results --junitxml=test-results/junit.xml
python performance_probe.py --requests 100 --workers 8 --output test-results/performance.json
python release_gate.py --junit test-results/junit.xml --probe test-results/performance.json --output test-results
```

[Стратегия](14_Quality_Lab/TEST_STRATEGY.md) · [Контракт](14_Quality_Lab/contracts/api-contract.json) · [CI и артефакты](https://github.com/l0s33r/QA-Portfolio/actions/workflows/quality-lab.yml).

## SQL и остальные компетенции

Из корня репозитория:

```sh
python 04_SQL/run_checks.py
python 04_SQL/run_checks.py --json
python -m pytest tests/
```

26 проверяемых SQL-запросов с независимыми ожидаемыми результатами, отрицательные проверки согласованности, JOIN/CTE/window functions. [Чек-листы и тест-дизайн](01_Test_Documentation), [Postman](03_API_Testing), [автоматизация](05_Automation), [логи](06_Logs_Analysis), [производительность](07_Performance_Testing), [BDD-спецификации](08_BDD_Features), [исследовательские сессии](09_Exploratory_Testing), [данные](10_Test_Data), [доступность](11_Accessibility), [мобильное тестирование](12_Mobile_Testing).

## Ограничения

В CI детерминированный локальный набор основной, внешние демо — справочные. Исторические логи не выдаются за текущие измерения. SQLite не равно MySQL/production, мобильные сценарии эмулируются, axe не доказывает соответствие всем требованиям доступности. Локальное измерение не является SLA. Портфолио показывает реализацию и инженерное мышление, не подтверждает сам по себе стаж или уровень Middle+.

[MIT](LICENSE) · [Профиль](https://github.com/l0s33r).
