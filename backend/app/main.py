from fastapi import FastAPI

app = FastAPI(
    title="LeeTrack API",
    description="AI-powered daily leetcode companion",
    version="0.1.0",
)

@app.get("/")
def root():
    return {
        "project":"LeeTrack",
        "tagline":"Solve. Track. Improve. Repeat",
        "message":"Welcome to LeeTrack API",
        "version":"0.1.0",
    }


@app.get("/health")
def health_check():
    return{
        "status":"healthy",
        "service":"leetrack-backend"
    }
