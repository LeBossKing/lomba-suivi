from celery import current_app
from django.db import connection
from django.http import JsonResponse
from django.core.cache import caches

# Create your views here.
def health_view(request):
    db_ok = redis_ok = celery_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        db_ok = False
    try:
        caches["default"].set("healthcheck", "1", timeout=5)
    except Exception:
        redis_ok = False
    try:
        replies = current_app.controle.inspect(timeout=1).ping() or {}
        celery_ok = bool(replies)
    except Exception:
        celery_ok = False
    status_code = 200 if db_ok and redis_ok else 503
    return JsonResponse({"status":"ok" if status_code == 200 else "degraded", "db": db_ok, "redis": redis_ok, "celery": celery_ok}, status=status_code)