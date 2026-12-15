from fastapi import FastAPI

from api.routes import auth

app = FastAPI()

def main():
    pass

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

app.router.include_router(auth.router, prefix="/api")

if __name__ == "__main__":
    main()



