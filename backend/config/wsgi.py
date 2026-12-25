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

if os.environ.get("VERCEL"):
    from django.core.management import call_command

    call_command("migrate", verbosity=0, interactive=False)

    if os.environ.get("OPENROUTER_API_KEY"):
        from analyzer.models import AIProviderConfig

        if not AIProviderConfig.objects.exists():
            AIProviderConfig.objects.create(
                name="OpenRouter Free",
                base_url="https://openrouter.ai/api/v1",
                model_name="openrouter/free",
                is_active=True,
            )

app = application
