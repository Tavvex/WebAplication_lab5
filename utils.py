from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def check_rights(required_role=None, allow_self=False):
    """
    Декоратор проверки прав доступа.

    required_role='admin' — доступ только для Администратора.
    allow_self=True       — разрешает доступ также пользователю,
                            чей user_id совпадает с URL-параметром user_id.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Для доступа к этой странице необходимо авторизоваться.', 'warning')
                return redirect(url_for('login'))

            if required_role == 'admin' and not current_user.has_role('Администратор'):
                # allow_self=True: обычный пользователь может действовать сам с собой
                if allow_self and kwargs.get('user_id') == current_user.id:
                    return f(*args, **kwargs)
                flash('У вас недостаточно прав для доступа к данной странице.', 'danger')
                return redirect(url_for('index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator
