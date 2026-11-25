"""Manipulador compartilhado do Mongo — import client/db daqui (server.py, routers, seed.py)."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING, IndexModel

load_dotenv(Path(__file__).parent.parent / ".env")

mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

logger = logging.getLogger(__name__)

# Uma entrada por coleção: cada campo pelo qual uma rota filtra, ordena ou remove duplicatas. Aplicado por ensure_indexes() na inicialização.
INDEXES: dict[str, list[IndexModel]] = {
    "status_checks": [IndexModel([("timestamp", DESCENDING)], name="timestamp_desc")],
    "users": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("email", ASCENDING)], name="email", unique=True),
    ],
    "labs": [IndexModel([("id", ASCENDING)], name="id", unique=True), IndexModel([("name", ASCENDING)], name="name")],
    "equipment": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("name", ASCENDING)], name="name"),
    ],
    "reservations": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("kind", ASCENDING), ("resource_id", ASCENDING), ("status", ASCENDING), ("start", ASCENDING)],
                   name="resource_overlap"),
        IndexModel([("user_id", ASCENDING), ("start", DESCENDING)], name="user_start"),
        IndexModel([("status", ASCENDING), ("start", DESCENDING)], name="status_start"),
    ],
    "notifications": [
        IndexModel([("id", ASCENDING)], name="id", unique=True),
        IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)], name="user_created"),
    ],
}


async def ensure_indexes() -> None:
    for collection, models in INDEXES.items():
        for model in models:  # Cria um índice por vez, se uma especificação falhar, só essa seja ignorada
            try:
                await db[collection].create_indexes([model])
            except Exception as exc:  # nunca bloqueie a inicialização por causa de um índice; a linha de log indica o que corrigir
                logger.error("ensure_indexes(%s.%s): %s", collection, model.document["name"], exc)
