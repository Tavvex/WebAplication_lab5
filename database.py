# Модели БД для лабораторной работы №5.
# Отличие от lab4: добавлена модель VisitLog для журналирования посещений,
# User получил метод has_role(), время хранится в московской временной зоне.

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone, timedelta

# UTC+3 — московское время; timedelta задаёт смещение от UTC.
MOSCOW_TZ = timezone(timedelta(hours=3))


def get_moscow_time():
    # Используется как callable-default в Column, поэтому без скобок в db.Column.
    return datetime.now(MOSCOW_TZ)


db = SQLAlchemy()


class Role(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200))

    users = db.relationship('User', back_populates='role')

    def __repr__(self):
        return f'<Role {self.name}>'


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    last_name = db.Column(db.String(100))
    first_name = db.Column(db.String(100), nullable=False)
    patronymic = db.Column(db.String(100))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=True)
    # default принимает callable: get_moscow_time вызывается SQLAlchemy при INSERT.
    created_at = db.Column(db.DateTime, default=get_moscow_time)

    role = db.relationship('Role', back_populates='users')
    # visit_logs — список всех записей журнала для данного пользователя.
    visit_logs = db.relationship('VisitLog', back_populates='user')

    @property
    def full_name(self):
        parts = []
        if self.last_name:
            parts.append(self.last_name)
        if self.first_name:
            parts.append(self.first_name)
        if self.patronymic:
            parts.append(self.patronymic)
        return ' '.join(parts) if parts else 'Не указано'

    def has_role(self, role_name):
        # Безопасная проверка роли: если role не назначена, возвращает False.
        return self.role and self.role.name == role_name

    def __repr__(self):
        return f'<User {self.username}>'


class VisitLog(db.Model):
    # Журнал посещений: каждая строка — один HTTP-запрос к любому маршруту.
    __tablename__ = 'visit_logs'

    id = db.Column(db.Integer, primary_key=True)
    path = db.Column(db.String(100), nullable=False)  # URL-путь запроса, например /user/1
    # nullable=True — запись создаётся и для анонимных пользователей.
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=get_moscow_time)

    user = db.relationship('User', back_populates='visit_logs')

    @property
    def user_display(self):
        # Человекочитаемое имя для отчётов: ФИО или пометка об анонимном пользователе.
        if self.user:
            return self.user.full_name
        return "Неаутентифицированный пользователь"

    def __repr__(self):
        return f'<VisitLog {self.path}>'