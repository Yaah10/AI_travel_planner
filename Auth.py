import os
import httpx
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

GOOGLE_CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI  = "http://localhost:8501/oauth2callback"

AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL         = "https://oauth2.googleapis.com/token"
USERINFO_URL      = "https://www.googleapis.com/oauth2/v3/userinfo"


def get_google_login_url():
    """Build the Google OAuth authorization URL."""
    params = (
        f"?client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={GOOGLE_REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=openid%20email%20profile"
        f"&access_type=offline"
        f"&prompt=select_account"
    )
    return AUTHORIZATION_URL + params


def exchange_code_for_token(code: str) -> dict:
    """Exchange the authorization code for an access token."""
    data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    response = httpx.post(TOKEN_URL, data=data)
    return response.json()


def get_user_info(access_token: str) -> dict:
    """Fetch the user's profile info from Google."""
    headers = {"Authorization": f"Bearer {access_token}"}
    response = httpx.get(USERINFO_URL, headers=headers)
    return response.json()


def handle_oauth_callback():
    """
    Called on every page load.
    If Google redirected back with ?code=..., exchange it for user info
    and store in session state.
    """
    params = st.query_params

    if "code" in params and "user" not in st.session_state:
        code = params["code"]
        try:
            token_data = exchange_code_for_token(code)
            access_token = token_data.get("access_token")
            if access_token:
                user_info = get_user_info(access_token)
                st.session_state["user"] = user_info
                # Clear the code from the URL
                st.query_params.clear()
                st.rerun()
            else:
                st.error("❌ Failed to get access token from Google.")
        except Exception as e:
            st.error(f"❌ OAuth error: {str(e)}")


def logout():
    """Clear the session."""
    for key in ["user", "loaded_trip"]:
        st.session_state.pop(key, None)
    st.rerun()