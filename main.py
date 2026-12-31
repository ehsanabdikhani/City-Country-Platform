from fastapi import FastAPI
from db_api import *

app = FastAPI()

@app.POST("/add_items")
async def add_items(request):
    data = await request.json()
    print(type(data))
    print(data)