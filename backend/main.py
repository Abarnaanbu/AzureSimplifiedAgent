from fastapi import FastAPI
from routes.chat import router as chat_router

app = FastAPI(
    title="Azure Operations Agent",
    version="1.0"
)
app.include_router(chat_router)
@app.get("/")
async def root():

    return {
        "application": "Azure Operations Agent",
        "status": "running"
    }


@app.get("/health")
async def health():

    return {
        "healthy": True
    }