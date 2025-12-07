from flask import Flask, redirect, url_for, session, request
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import os

app = Flask(__name__)
app.secret_key = "your_flask_secret_key"  # change this

# Your Google OAuth2 credentials
GOOGLE_CLIENT_ID = "YOUR_CLIENT_ID.apps.googleusercontent.com"
GOOGLE_CLIENT_SECRET = "YOUR_CLIENT_SECRET"

os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # only for http on localhost

REDIRECT_URI = "http://localhost:5000/callback"

# Scopes: what info you want (basic profile, email)
SCOPES = ["openid", "https://www.googleapis.com/auth/userinfo.email",
          "https://www.googleapis.com/auth/userinfo.profile"]


@app.route("/")
def index():
    user = session.get("user")
    if user:
        return f"Hello {user['name']} ({user['email']}) – you are logged in with Google!"
    return '<a href="/login">Login with Google</a>'


@app.route("/login")
def login():
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": "519886118010-gmngnhkpctk544452nde4idsb6sfeoo5.apps.googleusercontent.com",
                "client_secret": "****-lB1",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
    )
    flow.redirect_uri = REDIRECT_URI

    auth_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )

    session["state"] = state
    return redirect(auth_url)


@app.route("/callback")
def callback():
    state = session["state"]

    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": "519886118010-gmngnhkpctk544452nde4idsb6sfeoo5.apps.googleusercontent.com",
                "client_secret": "****-lB1",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
        state=state,
    )
    flow.redirect_uri = REDIRECT_URI

    authorization_response = request.url
    flow.fetch_token(authorization_response=authorization_response)

    credentials = flow.credentials
    idinfo = id_token.verify_oauth2_token(
        credentials.id_token,
        google_requests.Request(),
        GOOGLE_CLIENT_ID,
    )

    # idinfo now has user data like email, name, picture
    session["user"] = {
        "email": idinfo.get("email"),
        "name": idinfo.get("name"),
        "picture": idinfo.get("picture"),
    }

    return redirect(url_for("index"))


@app.route("/logout")
def logout():
    session.clear()
    return "Logged out. <a href='/'>Go home</a>"


if __name__ == "__main__":
    app.run(debug=True)

