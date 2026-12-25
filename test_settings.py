"""Тек тесттерді іске қосуға арналған Django баптаулары.

Тестіленетін жобаның баптауларын алып, тесттерге кедергі келтіретінін өзгертеміз:
- .env ішіндегі құпия мәндердің орнына жалған мәндер қоямыз;
- хаттар жіберілмейді, жадқа жиналады (django.core.mail.outbox);
- SQLite дерекқоры жадта, әр іске қосуда қайта жасалады;
- тесттер жылдам өтуі үшін құпиясөздің жылдам хешері.
"""
import os

os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("HOST_USER", "library@test.local")
os.environ.setdefault("HOST_PASSWORD", "test-password")

from Library_Management_System.settings import *  # noqa: E402,F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
