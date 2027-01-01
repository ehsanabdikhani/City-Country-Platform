from fastapi import FastAPI,Request
from db_api import *
import uvicorn

app = FastAPI()

@app.post("/add_items")
async def add_items_api(request:Request):
    data = await request.json()
    result = add_items(data)
    if not result:
        return {"ok": False, "error": "insert failed"}
    return {"ok": True, "added": len(data)}


@app.post("/fetch")
async def fetch_api(request:Request):
    data = await request.json()

    if len(data) != 1:
        return{"ok" : False , "value" : "just send one str element"}

    value = fetch_country_code(data[0])

    if not value:
        return {"ok": False, "value": "not found"}
    return {"ok": True, "value": value}


if __name__ == "__main__":
    uvicorn.run("main:app" , host="127.0.0.1" , port=8000 , reload=True)

