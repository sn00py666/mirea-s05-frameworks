# Система технических заявок · КР-4

Котовщиков Андрей Денисович, ЭФБО-01-24. [Предыдущие этапы](docs-history.md).

## ПР-13. Представления Django

В portal/views.py главная наследует TemplateView. В journal/views.py список, карточка, создание и редактирование используют ListView, DetailView, CreateView и UpdateView. DataMixin добавляет заголовок и задаёт по пять строк на страницу. Фильтры сохраняются через querystring. Изменения статуса принимаются только через POST.

## Запуск с Python 3.13

Создайте окружение и заполните пустую базу один раз.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py import_legacy
python manage.py check
python -m pytest -q
python manage.py runserver --insecure
```

Откройте http://127.0.0.1:8000/tickets/?sort=newest и перейдите на вторую страницу.
