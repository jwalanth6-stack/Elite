import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from config import settings
from database import Base, engine
# Import every model before create_all so SQLAlchemy knows every relationship.
from models.user import User
from models.character import Character
from models.quest import Quest
from models.boss import Boss
from models.inventory import InventoryItem
from models.focus import FocusSession
from routes import auth, quests, bosses, inventory, focus

@asynccontextmanager
async def lifespan(app):
    os.makedirs("database", exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield

app=FastAPI(title=settings.PROJECT_NAME,version=settings.PROJECT_VERSION,lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
templates=Jinja2Templates(directory="templates")

@app.get("/",response_class=HTMLResponse)
async def home(request:Request):
    return templates.TemplateResponse(request=request,name="index.html")

prefix=settings.API_V1_STR
app.include_router(auth.router,prefix=prefix)
app.include_router(quests.router,prefix=prefix)
app.include_router(bosses.router,prefix=prefix)
app.include_router(inventory.router,prefix=prefix)
app.include_router(focus.router,prefix=prefix)

@app.get("/health")
def health(): return {"status":"healthy","version":settings.PROJECT_VERSION}
