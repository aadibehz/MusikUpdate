"""
Tidal profile client.

Pulls favorites and listening history using tidalapi.
"""

import json
import os

import tidalapi

from models import UserTaste

SESSION_FILE = ".tidal-session/session.json"


def _get_session() -> tidalapi.Session:
    """Get or create a Tidal session. First run requires OAuth login."""
    session = tidalapi.Session()

    # Try to load saved session
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            data = json.load(f)
        session.load_oauth_session(
            token_type=data["token_type"],
            access_token=data["access_token"],
            refresh_token=data["refresh_token"],
        )
        if session.check_login():
            return session

    # New login flow
    login, future = session.login_oauth()
    print(f"\n🎵 Tidal Login Required")
    print(f"   Go to: {login.verification_uri_complete}")
    print(f"   Or enter code: {login.user_code}\n")
    future.result()  # blocks until user completes login

    # Save session for next time
    os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
    with open(SESSION_FILE, "w") as f:
        json.dump({
            "token_type": session.token_type,
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
        }, f)

    return session


def get_favorite_artists(limit: int = 30) -> list[str]:
    """Get user's favorite artists on Tidal."""
    session = _get_session()
    favorites = session.user.favorites
    artists = favorites.artists(limit=limit)
    return [a.name for a in artists]


def get_favorite_tracks(limit: int = 50) -> list[str]:
    """Get user's favorite tracks."""
    session = _get_session()
    favorites = session.user.favorites
    tracks = favorites.tracks(limit=limit)
    return [f"{t.artist.name} - {t.name}" for t in tracks]


def get_taste() -> UserTaste:
    """Build a taste profile from Tidal."""
    return UserTaste(
        top_artists=get_favorite_artists(),
        recent_tracks=get_favorite_tracks(),
    )
