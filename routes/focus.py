from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.focus import FocusSession
from routes.auth import current_user

router=APIRouter(prefix="/focus",tags=["focus"])

class FocusStart(BaseModel):
    minutes:int

@router.get("")
def history(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return db.query(FocusSession).filter(FocusSession.user_id==user.id).order_by(FocusSession.id.desc()).limit(20).all()

@router.post("/complete")
def complete(data:FocusStart,user:User=Depends(current_user),db:Session=Depends(get_db)):
    minutes=max(1,min(240,data.minutes)); xp=minutes*2; gold=max(1,minutes//5)
    s=FocusSession(user_id=user.id,minutes=minutes,completed=True); db.add(s)
    c=user.character; c.xp+=xp;c.gold+=gold
    while c.xp>=c.level*100:c.xp-=c.level*100;c.level+=1;c.max_hp+=10;c.hp=c.max_hp
    db.commit()
    return {"message":"Focus session complete","xp":xp,"gold":gold,"level":c.level}
