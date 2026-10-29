"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()

from pathlib import Path
from whitenoise import WhiteNoise

BASE_DIR = Path(__file__).resolve().parent.parent
application =WhiteNoise(application, root=BASE_DIR / "media", prefix="media/")
