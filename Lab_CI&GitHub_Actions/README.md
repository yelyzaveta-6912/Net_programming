# Лабораторна робота. CI з GitHub Actions


## Завдання
Побудувати CI-конвеєр у GitHub Actions для Web-застосунку. 
На кожен push у репозитарій конвеєр запускає тести, не пропускає код із покриттям нижче 90% і публікує Docker-образ у registry.


## Вказівки
Для встановлення необхідних залежностей виконати:
```bash
pip install -r requirements-dev.txt
```

Запуск автоматизованого тестування та аналіз покриття програмного коду:
```bash
python -m pytest --cov=app --cov-report=term-missing
```

Перевірка відповідності мінімальному порогу покриття (90%):
```bash
python -m coverage report --fail-under=90
```

Збирання та локальний запуск Docker-образу:
```bash
docker build -t happytails:local .
docker run --rm -p 5000:5000 happytails:local
```

Конфігурація CI-конвеєра міститься у файлі [ci.yml](ci.yml).
Автоматичне тестування, перевірка покриття, збирання та публікація Docker-образів здійснюються за допомогою GitHub Actions.


## Реалізація
### 1. Підготовка репозиторію та локальне тестування
Для виконання лабораторної роботи використано власний проєкт HappyTails — 
REST API інтернет-магазину товарів для домашніх тварин, розроблений із використанням Flask та SQLite.

Проєкт розміщено в публічному репозиторії [HappyTails](https://github.com/yelyzaveta-6912/happytails).

Основні компоненти проєкту наведено в таблиці:

| Файл або директорія | Призначення |
|---|---|
| [app/](app/) | Вихідний код вебзастосунку |
| [tests/](tests/) | Автоматизовані тести |
| [run.py](run.py) | Запуск вебсервісу |
| [requirements.txt](requirements.txt) | Основні залежності |
| [requirements-dev.txt](requirements-dev.txt) | Залежності для тестування |
| [pyproject.toml](pyproject.toml) | Конфігурація pytest та coverage |
| [Dockerfile](Dockerfile) | Конфігурація Docker-образу |
| [.dockerignore](.dockerignore) | Виключення зайвих файлів із контексту збирання |

Перед налаштуванням CI-конвеєра проведено локальне тестування:
```bash
python -m pytest --cov=app --cov-report=term-missing
```
Усі 35 тестів успішно пройдено, а загальне покриття програмного коду становило 94,57%, що перевищує встановлений поріг 90%.

<img width="1812" height="579" alt="Снимок экрана 2026-12-06 112043" src="https://github.com/user-attachments/assets/2c055135-f071-4cb5-a1c6-19546f19d5d8" />

<img width="1799" height="409" alt="Снимок экрана 2026-12-06 112055" src="https://github.com/user-attachments/assets/e2c804c0-841e-461d-8194-7736ce6f56ea" />

### 2. Налаштування CI-конвеєра GitHub Actions
Для автоматизації тестування, контролю покриття та публікації Docker-образів розроблено сценарій [.github/workflows/ci.yml](ci.yml).

CI-конвеєр складається з двох послідовних завдань (jobs):

| Завдання | Призначення |
|---|---|
| Tests and Coverage | Встановлення залежностей, запуск тестів, перевірка покриття та формування звітів |
| Docker Build and Push | Збирання, тегування та публікація Docker-образів |

Основні параметри конфігурації CI наведено в таблиці:
|---|---|
| Тригери | Push у main, Pull Request, Git-теги v*, ручний запуск |
| Середовище виконання | Ubuntu, Python 3.12 |
| Мінімальне покриття | 90% (COVERAGE_THRESHOLD) |
| Кешування залежностей | pip |
| Кешування Docker-шарів | GitHub Actions Cache |
| Звіти | JUnit XML, Coverage XML, HTML |
| Збереження артефактів | Навіть у разі невдалого тестування |
| Реєстри образів | Docker Hub та GHCR |
| Контроль послідовності | needs: test |

Для аутентифікації в Docker Hub створено персональний токен доступу з правами Repo Read & Write та терміном дії 90 днів.

<img width="839" height="640" alt="Снимок экрана 2026-12-06 140412" src="https://github.com/user-attachments/assets/45ca7419-48b7-4283-b4b6-e724122b081c" />

Облікові дані Docker Hub збережено у GitHub Secrets.
Для публікації в GHCR використано вбудований GITHUB_TOKEN із дозволом packages: write.

Після створення конфігурації CI виконано git commit та git push до основної гілки main.

<img width="1214" height="686" alt="Снимок экрана 2026-12-06 142137" src="https://github.com/user-attachments/assets/a1a51daa-f460-42b8-abc5-3cc9d3b26eb4" />

Перший запуск CI-конвеєра успішно завершено за 1 хв 15 с. Обидва завдання виконано послідовно без помилок.

<img width="1866" height="552" alt="Снимок экрана 2026-12-06 142315" src="https://github.com/user-attachments/assets/6cf4a066-6972-4897-b254-a2a335962403" />

У Job Summary сформовано таблицю покриття програмного коду. Отриманий показник становить близько 95% при необхідному мінімумі 90%.

<img width="1435" height="566" alt="Снимок экрана 2026-12-06 142326" src="https://github.com/user-attachments/assets/17bd75b1-1b50-4b2e-8eca-290c8d4e51f2" />

За результатами виконання конвеєра сформовано два артефакти: test-reports зі звітами тестування та .dockerbuild з інформацією про збирання Docker-образу.

<img width="1440" height="331" alt="Снимок экрана 2026-12-06 142709" src="https://github.com/user-attachments/assets/bdfe9f00-5161-43c5-8393-7b4ce441d62b" />

### 3. Публікація та перевірка Docker-образу в GHCR
Після успішного виконання CI-конвеєра Docker-образ автоматично опубліковано в GitHub Container Registry (GHCR).
Створений публічний пакет містить теги latest та sha-ae2a806, що відповідає конкретному Git-коміту.

<img width="938" height="580" alt="Снимок экрана 2026-12-08 113708" src="https://github.com/user-attachments/assets/ce14c123-a89b-42ac-9999-179de05f6d0f" />

Для перевірки працездатності образу виконано його завантаження та запуск на локальній машині:
```bash
docker pull ghcr.io/yelyzaveta-6912/happytails:latest
docker run -d --name happytails-ghcr -p 127.0.0.1:5002:5000 ghcr.io/yelyzaveta-6912/happytails:latest
```

За допомогою команд docker ps та curl перевірено стан контейнера і доступність вебсервісу. Отримано відповідь 200 OK із повідомленням `{"status":"ok"}`.

<img width="1787" height="545" alt="Снимок экрана 2026-12-08 114130" src="https://github.com/user-attachments/assets/c89ab624-c431-4bfb-97bc-cdd6811daf05" />

### 4. Удосконалення CI-конвеєра та перевірка кешування
Для відповідності вимогам завдання у файлі [ci.yml](ci.yml) додано формування анотації про недостатнє покриття,
тегування образу за назвою гілки та обмеження публікації Docker-образів під час Pull Request.

Внесені зміни завантажено до гілки main.

<img width="1461" height="291" alt="Снимок экрана 2026-12-08 115528" src="https://github.com/user-attachments/assets/28f5061c-2332-43c0-b141-97011fb604f8" />

Повторний запуск CI-конвеєра успішно завершено за 1 хв 02 с.

<img width="1852" height="558" alt="Снимок экрана 2026-12-08 115752" src="https://github.com/user-attachments/assets/f7a93278-6721-4e31-b37d-efa4c59a83e6" />

Для оцінювання ефективності кешування Docker-шарів порівняно результати першого та другого запусків CI.

<img width="1432" height="586" alt="Снимок экрана 2026-12-08 115713" src="https://github.com/user-attachments/assets/b9e461ea-bb21-43d0-a54b-7302f385b968" />

Під час повторного запуску тривалість збирання Docker-образу скоротилася на 56%, а загальна тривалість CI — на 17,33%.
Також підтверджено працездатність кешування Python-залежностей.

### 5. Перевірка негативного сценарію — недостатнє покриття
Для перевірки механізму контролю покриття створено окрему гілку `feature/stats`.
git switch -c feature/stats
```

<img width="782" height="132" alt="Снимок экрана 2026-12-08 115948" src="https://github.com/user-attachments/assets/353675b8-7822-4dea-9730-1660e530e3b4" />

У файлі [app/routes.py](app/routes.py) реалізовано новий маршрут `/api/stats`, призначений для обчислення статистичних показників:
кількості значень, середнього арифметичного, мінімуму, максимуму, вибіркової дисперсії, медіани та розмаху.

Для нового маршруту навмисно не створено тестів, що дозволило знизити загальне покриття програмного коду.

За результатами локального тестування всі 35 тестів пройшли успішно, проте покриття знизилося до 88%.

<img width="1790" height="801" alt="Снимок экрана 2026-12-08 120718" src="https://github.com/user-attachments/assets/0b0ae0c3-1dad-47f6-bd3a-75888e2aea4f" />

<img width="1797" height="362" alt="Снимок экрана 2026-12-08 120737" src="https://github.com/user-attachments/assets/46db53e7-5cdc-4416-bd74-8f893f37a03c" />

Виконано перевірку відповідності встановленому порогу:
```bash
python -m coverage report --precision=2 --fail-under=90
```

Отримано повідомлення про недостатнє покриття програмного коду.

<img width="1070" height="307" alt="Снимок экрана 2026-12-08 120823" src="https://github.com/user-attachments/assets/5bc8a6e2-b3a4-46d8-8d54-18ba974e5fb0" />

Зміни завантажено до віддаленого репозиторію в гілку `feature/stats`.

<img width="1043" height="543" alt="Снимок экрана 2026-12-08 122038" src="https://github.com/user-attachments/assets/1d934130-3431-4881-9a70-443266731a76" />

Створено Pull Request для об'єднання гілки `feature/stats` з основною гілкою `main`.

<img width="1557" height="873" alt="Снимок экрана 2026-12-08 122813" src="https://github.com/user-attachments/assets/76f3b134-bf0d-4a38-878d-937744c39ca2" />

Після автоматичного запуску CI-конвеєра всі тести пройшли успішно, однак перевірка покриття завершилася помилкою.

<img width="1425" height="1005" alt="Снимок экрана 2026-12-08 123302" src="https://github.com/user-attachments/assets/d091deda-f5de-431e-ac82-f432ac83529d" />

У результаті завдання Tests and Coverage завершилося зі статусом Failure, а Docker Build and Push було пропущено.

<img width="1431" height="440" alt="Снимок экрана 2026-12-08 123704" src="https://github.com/user-attachments/assets/f4d12f6b-cec0-4b5b-9fb6-5cab1e930874" />

У GitHub Actions сформовано анотацію Insufficient coverage із зазначенням фактичного покриття 88,17%.
Незважаючи на невдалий запуск, артефакт test-reports успішно збережено.

<img width="1435" height="663" alt="Снимок экрана 2026-12-08 123730" src="https://github.com/user-attachments/assets/4725e419-3c93-412a-b0b6-9cbbe799f179" />

Таким чином, підтверджено працездатність механізму контролю мінімального покриття та блокування збирання
і публікації Docker-образу в разі недосягнення встановленого порогу.

### 6. Відновлення покриття програмного коду
Для відновлення необхідного рівня покриття у файлі [tests/test_routes.py](tests/test_routes.py) реалізовано чотири додаткові тести для маршруту `/api/stats`.

Призначення розроблених тестів наведено в таблиці:

| Назва тесту | Призначення |
|---|---|
| `test_stats_empty` | Перевірка обробки порожнього запиту та повернення HTTP 400 |
| `test_stats_single_value` | Перевірка обчислення статистичних показників для одного значення |
| `test_stats_multiple_values` | Перевірка обчислень для непарної кількості значень |
| `test_stats_even_values` | Перевірка обчислень для парної кількості значень |

Після додавання тестів виконано повторне локальне тестування.
Усі 39 тестів успішно пройдено, а загальне покриття програмного коду збільшилося до 94,98%.

<img width="1070" height="272" alt="Снимок экрана 2026-12-08 124723" src="https://github.com/user-attachments/assets/d1366626-6d58-48d4-8962-ea5cee4f5995" />

Зміни збережено та завантажено до гілки `feature/stats`, що спричинило автоматичний повторний запуск CI-конвеєра.

<img width="1005" height="406" alt="Снимок экрана 2026-12-08 124744" src="https://github.com/user-attachments/assets/f71b76a7-165e-48e9-982a-60558dc346c0" />

За результатами повторного запуску обидва завдання CI-конвеєра успішно виконано за 1 хв 08 с.

<img width="1430" height="1010" alt="Снимок экрана 2026-12-08 125103" src="https://github.com/user-attachments/assets/3fead4a8-82ee-4c9e-81d7-3440fe28d3e5" />

Оскільки конвеєр запущено в межах Pull Request, кроки авторизації в Docker Hub та GHCR було пропущено.
Docker-образ успішно зібрано без його публікації в реєстрах.

<img width="1433" height="697" alt="Снимок экрана 2026-12-08 125156" src="https://github.com/user-attachments/assets/5a5b0676-4675-4b0d-a02e-2a6d75097858" />

Усі автоматизовані перевірки Pull Request завершилися успішно.
У результаті додавання чотирьох тестів загальне покриття програмного коду збільшилося на 6,81 відсоткового пункту.
Підтверджено відновлення працездатності CI-конвеєра та дотримання обмеження щодо публікації Docker-образів під час Pull Request.

### 7. Перевірка негативного сценарію — провалений тест
Для перевірки реакції CI-конвеєра на невдале тестування у файлі [tests/test_routes.py](tests/test_routes.py)
тимчасово змінено очікуване значення середнього арифметичного в тесті `test_stats_single_value` з 5.0 на 10.0.

Зміни збережено та завантажено до гілки `feature/stats`, після чого автоматично запущено CI-конвеєр.

<img width="1802" height="357" alt="Снимок экрана 2026-12-08 140229" src="https://github.com/user-attachments/assets/1a307b54-2337-432c-b163-c0c8ee3c04f2" />

<img width="1798" height="817" alt="Снимок экрана 2026-12-08 140241" src="https://github.com/user-attachments/assets/1863b428-062f-4791-8fb2-c7c5686c27e3" />

Під час виконання кроку Run tests виявлено невідповідність фактичного та очікуваного результатів.
Один тест завершився помилкою AssertionError, решта 38 тестів пройшли успішно.

<img width="1427" height="692" alt="Снимок экрана 2026-12-08 141054" src="https://github.com/user-attachments/assets/febdb964-6d60-4a59-8655-a4d39650ef4d" />

Внаслідок невдалого тестування CI-конвеєр завершився зі статусом Failure за 27 секунд.
Завдання Docker Build and Push було пропущено.

<img width="1433" height="442" alt="Снимок экрана 2026-12-08 140420" src="https://github.com/user-attachments/assets/6a9f6ef3-be9f-45ca-b4a8-1b769a389c0e" />

Перевірку мінімального покриття не виконано, проте завдяки параметру `if: always()` звіти тестування успішно збережено в артефакті test-reports.

<img width="1425" height="552" alt="Снимок экрана 2026-12-08 140433" src="https://github.com/user-attachments/assets/a62223fd-2354-4f52-805d-eabc323972e3" />

Після завершення експерименту відновлено правильне очікуване значення 5.0 у тесті `test_stats_single_value`.
Pull Request об'єднано з основною гілкою `main`.

Для синхронізації локального репозиторію виконано:
```bash
git switch main
git pull origin main
git status
```

Успішне оновлення локальної гілки та відсутність незбережених змін підтверджено:

<img width="828" height="598" alt="Снимок экрана 2026-12-08 141603" src="https://github.com/user-attachments/assets/052df363-e5b5-4d42-8a8e-339c353603bc" />

Таким чином, підтверджено працездатність механізму автоматичної зупинки CI-конвеєра в разі проваленого тесту зі збереженням звітів для подальшого аналізу помилок.

### 8. Семантичне версіонування Docker-образів
Після об'єднання Pull Request з основною гілкою `main` створено Git-тег `v1.0.0` для позначення стабільної версії застосунку.

Для створення та публікації тегу виконано такі команди:
```bash
git tag v1.0.0
git push origin v1.0.0
git tag
```

Результат виконання команд наведено на рисунку:

<img width="727" height="208" alt="Снимок экрана 2026-12-08 141800" src="https://github.com/user-attachments/assets/48b4ff1e-649c-4f7a-9331-0c00e2d95564" />

Публікація тегу спричинила автоматичний запуск CI-конвеєра, оскільки у файлі [ci.yml](ci.yml) передбачено відповідний тригер:
```yaml
push:
  branches: [main]
  tags: ["v*"]
```

Для автоматичного формування тегів Docker-образів використано `docker/metadata-action`.
Після успішного виконання CI-конвеєра в GitHub Container Registry з'явився Docker-образ із тегами `1.0.0`, `latest` та `sha-07b6f71`.

<img width="975" height="627" alt="Снимок экрана 2026-12-08 141915" src="https://github.com/user-attachments/assets/3f1224f2-7200-4f09-8015-d68a6ef0fc1d" />

[Опублікований пакет HappyTails у GHCR](https://github.com/yelyzaveta-6912/happytails/pkgs/container/happytails)

Для завантаження конкретної версії Docker-образу можна використати команду:
```bash
docker pull ghcr.io/yelyzaveta-6912/happytails:1.0.0
```

В результаті реалізовано автоматичне семантичне версіонування Docker-образів, що забезпечує можливість ідентифікації,
завантаження та використання конкретної версії застосунку.

### 9. Налаштування захисту основної гілки (Branch Protection)
Для запобігання потраплянню неперевіреного коду до основної гілки репозиторію налаштовано механізм Branch Protection.

У розділі Settings → Branches створено правило захисту для гілки `main`.

<img width="1171" height="436" alt="Снимок экрана 2026-12-08 142058" src="https://github.com/user-attachments/assets/61d228d6-e80a-485f-871b-dcc97074196a" />

Під час налаштування правила активовано такі параметри:

| Параметр | Призначення |
|---|---|
| Require a pull request before merging | Обов'язкове створення Pull Request перед об'єднанням змін |
| Require status checks to pass before merging | Обов'язкове успішне проходження автоматизованих перевірок |
| Require branches to be up to date before merging | Перевірка актуальності гілки перед об'єднанням |
| Tests and Coverage | Обов'язкова перевірка тестів та мінімального покриття |

<img width="1142" height="862" alt="Снимок экрана 2026-12-08 142125" src="https://github.com/user-attachments/assets/0b91513e-cccc-4137-a011-68e7ae54218d" />

Після збереження налаштувань створене правило відображається у списку Branch Protection Rules та застосовується до гілки `main`.

<img width="1161" height="142" alt="Снимок экрана 2026-12-08 142217" src="https://github.com/user-attachments/assets/1f7a8be1-678a-4b0a-b2ba-0ad1d9e66f74" />

Налаштований механізм забезпечує контроль якості програмного коду перед об'єднанням змін. 
Pull Request із проваленими тестами або покриттям нижче 90% не задовольнятиме вимоги обов'язкової перевірки Tests and Coverage.

## Зведені результати виконання CI-конвеєра
У процесі виконання лабораторної роботи перевірено три основні сценарії роботи CI-конвеєра.

| Показник | Успішний запуск | Недостатнє покриття | Провалений тест |
|---|---|---|---|
| Успішні тести | 39 | 35 | 38 |
| Провалені тести | 0 | 0 | 1 |
| Покриття | 94,98% | 88,17% | Не перевірено поріг |
| Run tests | Success | Success | Failure |
| Check coverage threshold | Success | Failure | Skipped |
| Upload test reports | Success | Success | Success |
| Generate Job Summary | Success | Success | Success |
| Docker Build and Push | Success | Skipped | Skipped |
| Загальний статус CI | Success | Failure | Failure |
| Тривалість | 68 с | 32 с | 27 с |

Отримані результати підтверджують коректну роботу механізмів автоматизованого тестування, контролю покриття, 
умовного збирання Docker-образів та збереження звітів.

## Посилання
- [Репозиторій проєкту HappyTails](https://github.com/yelyzaveta-6912/happytails)
- [Конфігурація CI-конвеєра](ci.yml)
- [Успішний запуск CI — 94,98%](URL_SUCCESS)
- [Невдалий запуск CI — недостатнє покриття 88,17%](URL_COVERAGE_FAILURE)
- [Невдалий запуск CI — провалений тест](URL_TEST_FAILURE)
- [Пакет HappyTails у GitHub Container Registry](https://github.com/yelyzaveta-6912/happytails/pkgs/container/happytails)
- [Docker Hub — HappyTails](https://hub.docker.com/r/yelyzaveta12/happytails)
