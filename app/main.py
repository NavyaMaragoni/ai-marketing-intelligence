from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "AI Marketing Intelligence Assistant is running!"}
