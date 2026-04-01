import os

from authlib.integrations.starlette_client import OAuth
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

app = FastAPI()

# 🔐 REQUIRED: session to store OAuth state
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY"))

oauth = OAuth()

# 🔑 Register Google OAuth
oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    # Google provides this config endpoint (auto handles URLs)
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    # What data you want
    client_kwargs={"scope": "openid email profile"},
)


@app.get("/")
def home():
    return {"message": "Hello World"}


# 🚀 Step 1: Send user to Google
@app.get("/login")
async def login(request: Request):
    redirect_uri = "http://127.0.0.1:8000/auth"
    return await oauth.google.authorize_redirect(request, redirect_uri)


# 🔁 Step 2: Google redirects here
@app.get("/auth")
async def auth(request: Request):
    token = await oauth.google.authorize_access_token(request)
    user = token.get("userinfo")

    return RedirectResponse(url=f"/welcome?name={user['name']}&email={user['email']}")


@app.get("/welcome")
def welcome(name: str, email: str):
    return {"message": f"Welcome {name}", "email": email}
