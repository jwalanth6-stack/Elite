from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.quest import Quest
from models.character import Character
from routes.auth import current_user

router = APIRouter(prefix="/quests", tags=["quests"])

class QuestCreate(BaseModel):
    title: str
    description: str = ""
    quest_type: str = "todo"
    difficulty: int = 1

def reward(c: Character, xp: int, gold: int):
    c.xp += xp; c.gold += gold
    while c.xp >= c.level * 100:
        c.xp -= c.level * 100
        c.level += 1
        c.max_hp += 10
        c.hp = c.max_hp

@router.get("")
def list_quests(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(Quest).filter(Quest.user_id == user.id).order_by(Quest.completed, Quest.id.desc()).all()

@router.post("")
def create_quest(data: QuestCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    d = max(1, min(5, data.difficulty))
    q = Quest(user_id=user.id, title=data.title.strip(), description=data.description,
              quest_type=data.quest_type, difficulty=d, xp_reward=d*25, gold_reward=d*10)
    db.add(q); db.commit(); db.refresh(q); return q

@router.post("/{qid}/complete")
def complete(qid: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    q = db.query(Quest).filter(Quest.id==qid, Quest.user_id==user.id).first()
    if not q: raise HTTPException(404,"Quest not found")
    if q.completed: return {"message":"Already completed","quest":q}
    q.completed=True; q.completed_at=datetime.utcnow()
    c=user.character; reward(c,q.xp_reward,q.gold_reward); c.streak += 1
    db.commit()
    return {"message":"Quest complete","xp":q.xp_reward,"gold":q.gold_reward,"level":c.level}
