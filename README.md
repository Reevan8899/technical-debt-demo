# Technical Debt Demo

![Quality Gate](docs/alert_status.svg) ![Maintainability](docs/sqale_rating.svg) ![Coverage](docs/coverage.svg)

Бейджи получены через API SonarQube Community Build для проверенного кода версии `v1-clean`. Это снимок замера. В [workflow](.github/workflows/quality.yml) каждый прогон формирует новые отчёты.

## Что изменилось

В `v0-dirty` две копии расчёта ожидали объект с полями `price` и `qty`, хотя метод добавления сохранял кортеж. В `v1-clean` сумма вычисляется в четыре шага. Сначала учитывается цена единицы, затем категория клиента, доставка и бонус за заказ свыше 10 000 рублей. Неположительные количества из старых данных пропускаются. Для новых позиций действует проверка при добавлении.

| Показатель | v0-dirty | v1-clean |
|---|---:|---:|
| Pylint для orders.py | 7,92 | 10,00 |
| CC основной функции | 14 | 1 |
| MI модуля | 41,12 | 49,40 |
| Долг SonarQube, мин | 28 | 0 |
| Дублирование | 70,7 % | 0 % |
| Покрытие | 0 % | 100 % |

Для проверки истории используйте `git diff v0-dirty v1-clean -- app`. Открытая задача TD-09 — интеграционная проверка почтового адаптера на тестовом сервере. Критерий приёмки — одна доставка в тестовый ящик и корректная передача ошибки при разрыве соединения. Сейчас отправитель передаётся параметром, unit-тесты не используют сеть.

## Как проверить

Нужны Python 3.12 и активированное виртуальное окружение. В Windows выполните `py -3.12 -m venv .venv` и `.\.venv\Scripts\Activate.ps1`. В Linux выполните `python3.12 -m venv .venv` и `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python -m pytest -q --cov=app --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=90
pylint app
radon cc app/orders.py -s -a
radon mi app/orders.py -s
```

Пример расчёта для VIP-покупателя с доставкой экономклассом.

```python
from app.orders import calculate_order_total

assert calculate_order_total([(200, 100)], "VIP", "economy") == 14850
```

## Анализ мутаций

Запускайте в чистой копии проекта. Cosmic Ray временно меняет файлы приложения. Для повторного прогона используйте новое имя сессии.

```sh
pytest -q -x -p no:cacheprovider tests
cosmic-ray init cosmic-ray.toml session.sqlite
cosmic-ray exec cosmic-ray.toml session.sqlite
cosmic-ray dump session.sqlite > mutations.jsonl
cr-report session.sqlite --show-diff
python ci/mutation_score.py mutations.jsonl
```

Тесты обнаружили 149 из 151 мутации (98,68 %). Две оставшиеся меняют проверку нулевого количества. Для конечной цены ноль единиц даёт тот же итог, что и пропуск позиции.

## Контроль качества

В GitHub Actions используется отдельный контейнер SonarQube на временном runner. [Настройка порогов](ci/gate.py) запрещает новые замечания, покрытие ниже 80 %, дублирование выше 3 % и рейтинг сопровождаемости хуже A. Малые изменения тоже проверяются. Дополнительные ограничения для пакета — покрытие от 90 %, Pylint от 9 и Mutation Score строго выше 70 %.

[Скрипт анализа](ci/quality.py) предназначен только для свежего одноразового сервера с заводскими настройками. Он меняет начальный пароль, создаёт проект и отзывает временный токен после анализа. История строится по экспортам последних десяти коммитов первой родительской линии. В PR последним анализируется результат пробного слияния с основной веткой. Статус определяет последний снимок.

Артефакт `quality-history` содержит `metrics_history.csv`, `trend.png` и результаты SonarQube по SHA. Артефакт `mutation-analysis` содержит протоколы Cosmic Ray. Для блокировки слияния нужны две обязательные проверки — `SonarQube Quality Gate` и `Mutation Score`.
