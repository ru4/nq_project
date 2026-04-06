"""
WSGI config for nq project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nq.settings')

# if os.environ.get('DEBUG'):
#     debugpy.listen(("0.0.0.0", 5678))
#     print("--- DEBUGPY IS LISTENING ON 5678 ---", flush=True)
#     debugpy.wait_for_client()
    
application = get_wsgi_application()
