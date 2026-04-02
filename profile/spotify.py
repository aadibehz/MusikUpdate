"""
Spotify profile client.

Pulls top artists, genres, and recent listening history using spotipy.
"""

import spotipy
from spotipy.oauth2 import SpotifyOAuth

from config.settings import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI
from models import UserTaste


SCOPES = "user-top-read user-read-recently-played user-library-read"


def _get_client() -> spotipy.Spotify:
    auth_manager = SpotifyOAuth(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET,
        redirect_uri=SPOTIFY_REDIRECT_URI,
        scope=SCOPES,
        cache_path=".spotify-cache",
    )
    return spotipy.Spotify(auth_manager=auth_manager)


def get_top_artists(limit: int = 30, time_range: str = "medium_term") -> list[str]:
    """Get user's top artists. time_range: short_term, medium_term, long_term."""
    sp = _get_client()
    results = sp.current_user_top_artists(limit=limit, time_range=time_range)
    return [artist["name"] for artist in results["items"]]


def get_top_genres(limit: int = 30, time_range: str = "medium_term") -> list[str]:
    """Extract top genres from user's top artists."""
    sp = _get_client()
    results = sp.current_user_top_artists(limit=limit, time_range=time_range)
    genre_count: dict[str, int] = {}
    for artist in results["items"]:
        for genre in artist.get("genres", []):
            genre_count[genre] = genre_count.get(genre, 0) + 1
    return sorted(genre_count, key=genre_count.get, reverse=True)[:20]


def get_recent_artists(limit: int = 50) -> list[str]:
    """Get artists from recently played tracks."""
    sp = _get_client()
    results = sp.current_user_recently_played(limit=limit)
    seen = set()
    artists = []
    for item in results["items"]:
        name = item["track"]["artists"][0]["name"]
        if name not in seen:
            seen.add(name)
            artists.append(name)
    return artists


def get_taste() -> UserTaste:
    """Build a complete taste profile from Spotify."""
    return UserTaste(
        top_artists=get_top_artists(),
        top_genres=get_top_genres(),
        recent_artists=get_recent_artists(),
    )
