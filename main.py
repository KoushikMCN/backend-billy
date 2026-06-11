from fastapi import FastAPI
from routers.bill import router as bill_router

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Welcome to Billy!"}

app.include_router(bill_router)