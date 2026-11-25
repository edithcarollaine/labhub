"""Auxiliares de data no lado do servidor. O relógio do pod está em UTC — ancore o "hoje" aqui, nunca no navegador."""

import os
from datetime import datetime
from zoneinfo import ZoneInfo


def today_iso(tz: str | None = None) -> str:
    """A data de hoje no formato AAAA-MM-DD em tz (padrão: variável de ambiente APP_TZ, caso contrário UTC)."""
    zone = tz or os.environ.get("APP_TZ", "UTC")
    return datetime.now(ZoneInfo(zone)).strftime("%Y-%m-%d")


def now_local_iso(tz: str | None = None) -> str:
    """Horário local atual (relógio de parede) no formato AAAA-MM-DDTHH:MM em tz (padrão: variável de ambiente APP_TZ, caso contrário UTC)."""
    zone = tz or os.environ.get("APP_TZ", "UTC")
    return datetime.now(ZoneInfo(zone)).strftime("%Y-%m-%dT%H:%M")
