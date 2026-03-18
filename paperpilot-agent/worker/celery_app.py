from __future__ import annotations

import os
from uuid import uuid4

try:
    from celery import Celery  # type: ignore
except Exception:  # pragma: no cover
    class _Result:
        def __init__(self, result=None):
            self.id = uuid4().hex[:12]
            self.result = result

    class _TaskWrapper:
        def __init__(self, fn):
            self.fn = fn
            self.__name__ = fn.__name__

        def __call__(self, *args, **kwargs):
            return self.fn(*args, **kwargs)

        def delay(self, *args, **kwargs):
            return _Result(self.fn(*args, **kwargs))

    class Celery:  # pragma: no cover
        def __init__(self, *args, **kwargs):
            self.conf = {}

        def task(self, *args, **kwargs):
            def decorator(fn):
                return _TaskWrapper(fn)
            return decorator


REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
celery_app = Celery("paperpilot", broker=REDIS_URL, backend=REDIS_URL)
if hasattr(celery_app, "conf"):
    try:
        celery_app.conf.update(
            task_serializer="json",
            accept_content=["json"],
            result_serializer="json",
            task_always_eager=os.getenv("CELERY_TASK_ALWAYS_EAGER", "false").lower() == "true",
        )
    except Exception:
        pass
