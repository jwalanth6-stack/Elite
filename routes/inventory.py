from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from routes.auth import current_user

router=APIRouter(prefix="/inventory",tags=["inventory"])

@router.get("")
def inventory(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return user.character.inventory
