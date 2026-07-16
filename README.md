# Проект Library


Library - это проект ребалансировки для библиотек.




## Используемые технологии
*Проект реализован с использованием следующего функционала*: 
- Python 3.12
- Django 5.1.1 
- Django REST Framework 3.15.2


Все необходимые для работы Library зависимости перечислены в requirements.txt.  
Рекомендуется перед установкой развернуть виртуальное окружение с верисей python 3.12:  

Bash:
```
py -3.12 -m venv venv 
```

Для установки зависимостей необходимо выполнить установку зависимостей:
```
pip install -r requirements.txt
```


## Примеры запросов API
При локальном запуске проекта документация доступна по адресу:
```
http://localhost/api/swagger/
```

**Получение плана ребалансировки**
```
GET /api/rebalance/

```

```
Content type: application/json

{
    "plan": [
        {
            "book": "Мастер и Маргарита",
            "from_library": "Библиотека Север",
            "to_library": "Библиотека Центр",
            "amount": 10,
            "reason": "Избыток у отправителя: 40 шт., свободное место у получателя: 65 шт."
        }
    ]
}
```

200 - Удачное выполнение запроса  



### Как запустить проект:

Клонировать репозиторий и перейти в него в командной строке:

```
git clone https://github.com/Andrey-Dubov-25/library
```

```
cd library/library
```

```
Cоздать и активировать виртуальное окружение:

```

```
python3 -m venv venv
```

```
source venv/Scripts/activate
```

Установить зависимости из файла requirements.txt:

```
pip install -r requirements.txt
```

Выполнить миграции:

```
python3 manage.py migrate
```

Запустить проект:

```
python3 manage.py runserver
```


**Через Docker**

Клонировать репозиторий и перейти в него в командной строке:

```
git clone https://github.com/Andrey-Dubov-25/library
```

```
cd library
```

Запустить контейнеры:

```
docker compose up --build
```

Собрать статику:

```
docker compose exec library python manage.py collectstatic --noinput
```

```
docker compose exec library cp -r /app/collected_static/. /library_static/static/ 

```
Применить миграции:

```
docker compose exec library python manage.py migrate
```

Создать суперпользователя:

```
docker compose exec library python manage.py createsuperuser
```

**Запуск тестов**

Перед запуском тестов убедитесь, что вы находитесь в корневой директории проекта library и DEBUG=True, после чего выполните команду:


```
cd library
```

Запуск тестов на pytest:

```
pytest
```

Запуск flake8:

```
flake8
```