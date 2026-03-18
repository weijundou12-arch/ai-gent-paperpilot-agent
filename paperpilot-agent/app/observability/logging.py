from __future__ import annotations

import logging
import os
from typing import Optional

_LOGGING_CONFIGURED = False


def configure_logging() -> None:
    global _LOGGING_CONFIGURED
    if _LOGGING_CONFIGURED:
        return
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | trace=%(trace_id)s | %(message)s",
    )
    _LOGGING_CONFIGURED = True


class TraceAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        extra = kwargs.setdefault("extra", {})
        extra.setdefault("trace_id", self.extra.get("trace_id", "-"))
        return msg, kwargs


def get_logger(name: str, trace_id: Optional[str] = None) -> TraceAdapter:
    configure_logging()
    return TraceAdapter(logging.getLogger(name), {"trace_id": trace_id or "-"})
