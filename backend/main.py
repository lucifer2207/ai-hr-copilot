from fastapi import FastAPI
from backend.routers import chat, documents, health
from backend.utils.db_init import init_db
from backend.routers import users
from backend.routers import auth



app = FastAPI(title="AI HR Copilot")

@app.on_event("startup")
def startup_event():
    init_db()

app.include_router(health.router)
app.include_router(chat.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(auth.router, prefix="/api")

