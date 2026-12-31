from fastapi import FastAPI
from db_api import *
import uvicorn

app = FastAPI()

@app.POST("/add_items")
async def add_items(request):
    data = await request.json()
    print(type(data))
    print(data)


if __name__ == "__main__":
    uvicorn.run("api:app" , host="127.0.0.1" , port=8000 , reload=True)

