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

## ПР-14. Пользователи и доступ

Отдельная база db4.sqlite3 нужна из-за перехода на accounts.User (AbstractUser). После импорта 12 учебных заявок принадлежат архивному пользователю legacy. Для демонстрации задайте ему пароль локально командой `python manage.py changepassword legacy`, затем выполните `python manage.py setup_roles legacy`. В профиле появится число открытых заявок. Администратора можно создать через `python manage.py createsuperuser`.

Откройте /accounts/signup/, зарегистрируйте второго пользователя с другой почтой. Список будет пустым, а /tickets/1/ вернёт 404. При создании владелец назначается сервером. Логин изменить через профиль нельзя. Каталог специалистов и общая статистика доступны гостям. Для восстановления пароля используйте ссылку «Забыли пароль?» на странице входа. Django записывает письма в локальный каталог sent_emails. Не публикуйте его содержимое.
