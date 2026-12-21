"""Test package bootstrap (minimal Django settings for template rendering)."""

import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        USE_I18N=True,
        TEMPLATES=[
            {
                'BACKEND': 'django.template.backends.django.DjangoTemplates',
                'DIRS': [],
                'APP_DIRS': False,
                'OPTIONS': {},
            },
        ],
    )
    django.setup()