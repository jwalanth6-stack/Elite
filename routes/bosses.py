from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.boss import Boss
from routes.auth import current_user

router=APIRouter(prefix="/bosses",tags=["bosses"])

@router.get("")
def bosses(user:User=Depends(current_user),db:Session=Depends(get_db)):
    c=user.character
    b=db.query(Boss).filter(Boss.character_id==c.id,Boss.defeated==False).first()
    if not b:
        b=Boss(character_id=c.id,name="The Procrastination Beast",max_hp=1000,hp=1000)
        db.add(b);db.commit();db.refresh(b)
    return b

@router.post("/{bid}/attack")
def attack(bid:int,user:User=Depends(current_user),db:Session=Depends(get_db)):
    b=db.query(Boss).filter(Boss.id==bid,Boss.character_id==user.character.id).first()
    if not b: raise HTTPException(404,"Boss not found")
    if b.defeated:return {"message":"Boss already defeated","damage":0,"hp":0}
    damage=max(10,user.character.level*15)
    b.hp=max(0,b.hp-damage)
    if b.hp==0:
        b.defeated=True;user.character.xp+=b.xp_reward;user.character.gold+=b.gold_reward
    db.commit()
    return {"message":"Critical hit!" if damage>=50 else "Hit!","damage":damage,"hp":b.hp,"max_hp":b.max_hp,"defeated":b.defeated}
