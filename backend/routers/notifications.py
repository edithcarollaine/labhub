from typing import List

from fastapi import APIRouter, Depends, HTTPException

from lib.auth import get_current_user
from lib.db import db
from models.schemas import Notification

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=List[Notification])
async def list_notifications(user: dict = Depends(get_current_user)):
    """Retorna as 50 notificações mais recentes do usuário autenticado."""
    docs = await db.notifications.find({"user_id": user["id"]}, {"_id": 0}).sort("created_at", -1).to_list(50)
    return [Notification(**doc) for doc in docs]


@router.post("/read-all")
async def read_all(user: dict = Depends(get_current_user)):
    """Marca todas as notificações não lidas do usuário como lidas e retorna a quantidade atualizada."""
    result = await db.notifications.update_many({"user_id": user["id"], "read": False}, {"$set": {"read": True}})
    return {"updated": result.modified_count}


@router.post("/{notification_id}/read", response_model=Notification)
async def mark_read(notification_id: str, user: dict = Depends(get_current_user)):
    """Busca uma notificação específica do usuário, marca como lida e retorna os dados atualizados."""
    querry = {"id": notification_id, "user_id": user["id"]}  # Restrito ao proprietário; demais usuários recebem erro 404.
    doc = await db.notifications.find_one(querry, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Notificação não encontrada")
    await db.notifications.update_one(querry, {"$set": {"read": True}})
    return Notification(**{**doc, "read": True})
