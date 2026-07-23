from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.bill import router as bill_router
from routers.user import router as user_router
from routers.item import router as item_router
from routers.member import router as member_router
from routers.allocations import router as allocations_router
from workers.task import process_bill

app = FastAPI()

print("Starting the application...")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to Billy!"}

@app.get("/trial")
def trial():
    task = process_bill.delay("trial room id")
    return {"message": "Trial route!", "task_id": task.id}

app.include_router(bill_router)
app.include_router(user_router)
app.include_router(item_router, prefix="/rooms/{room_id}")
app.include_router(member_router, prefix="/rooms/{room_id}")
app.include_router(allocations_router, prefix="/rooms/{room_id}")