# Агент-консультант учебного центра

Агент на LangGraph использует YandexGPT для выбора инструментов и формирования ответа. История диалога хранится в SQLite, трассы передаются в Langfuse.

## Инструменты

| Инструмент | Назначение |
|---|---|
| `find_course` | Поиск курса и его описания |
| `get_schedule` | Получение расписания |
| `calculate_tuition` | Расчёт стоимости со скидкой |

## Запуск

В файле `.env` задаются ключи YandexGPT и Langfuse по шаблону `.env.example`.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m agent --demo
```

Интерактивный диалог

```powershell
.\.venv\Scripts\python.exe -m agent
```
![Диалог](images/image-2.png)

Запуск в Docker

```powershell
docker compose build
docker compose run --rm agent
```

## Результаты

Для демонстрации сделан ноутбук agent_demo.ipynb

### Трейсы Langfuse
![Трейсы](images/image.png)

Выбор инструмента:    
![Выбор инструмента 1](images/tool-selection.png)
![Выбор инструмента 2](images/tool-selection-1.png)
![Выбор инструмента 3](images/tool-selection-2.png)
### История диалога в SQLite

База сохраняется в `data/checkpoints.sqlite`.
![Checkpoints](images/image-1.png)

