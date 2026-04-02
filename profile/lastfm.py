"""
Last.fm profile client.

Pulls top artists and recent scrobbles using pylast.
"""

import pylast

from config.settings import LASTFM_API_KEY, LASTFM_USERNAME
from models import UserTaste


def _get_network() -> pylast.LastFMNetwork:
    return pylast.LastFMNetwork(api_key=LASTFM_API_KEY)


def _get_user() -> pylast.User:
    network = _get_network()
    return network.get_user(LASTFM_USERNAME)


def get_top_artists(period: str = pylast.PERIOD_3MONTHS, limit: int = 30) -> list[str]:
    """Get top artists for the configured user.

    period: PERIOD_7DAYS, PERIOD_1MONTHS, PERIOD_3MONTHS, PERIOD_6MONTHS,
            PERIOD_12MONTHS, PERIOD_OVERALL
    """
    user = _get_user()
    top = user.get_top_artists(period=period, limit=limit)
    return [item.item.name for item in top]


def get_recent_tracks(limit: int = 50) -> list[str]:
    """Get recently scrobbled track names."""
    user = _get_user()
    recent = user.get_recent_tracks(limit=limit)
    return [f"{track.track.artist} - {track.track.title}" for track in recent]


def get_recent_artists(limit: int = 50) -> list[str]:
    """Get unique artists from recent scrobbles."""
    user = _get_user()
    recent = user.get_recent_tracks(limit=limit)
    seen = set()
    artists = []
    for track in recent:
        name = str(track.track.artist)
        if name not in seen:
            seen.add(name)
            artists.append(name)
    return artists


def get_taste() -> UserTaste:
    """Build a taste profile from Last.fm."""
    return UserTaste(
        top_artists=get_top_artists(),
        recent_artists=get_recent_artists(),
        recent_tracks=get_recent_tracks(),
    )
