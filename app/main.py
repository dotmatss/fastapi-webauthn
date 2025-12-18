from fastapi import FastAPI
import uvicorn
from starlette.middleware.cors import CORSMiddleware

from app.routers import webauth_routes

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(webauth_routes.router, prefix="/api/webauthn", tags=["webauthn"])

# run uvicorn server
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)