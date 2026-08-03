"""
extensions.py

Shared Flask extension instances (CSRF protection, rate limiter).
Kept separate from app.py to avoid circular imports between routes
and the application factory.
"""

from flask_wtf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

csrf = CSRFProtect()

limiter = Limiter(key_func=get_remote_address)
