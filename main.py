from fastapi import FastAPI
from routers.bill import router as bill_router
from routers.item import router as item_router
from routers.allocations import router as allocations_router

app = FastAPI()

print("Starting the application...")

@app.get("/")
def read_root():
    return {"message": "Welcome to Billy!"}

app.include_router(bill_router)
app.include_router(item_router, prefix="/rooms/{room_id}")
app.include_router(allocations_router, prefix="/rooms/{room_id}")