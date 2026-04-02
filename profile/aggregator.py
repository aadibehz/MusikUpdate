"""
Aggregates taste profiles across all connected services.

Merges Spotify, Last.fm, and Tidal data into a single UserTaste.
"""

from models import UserTaste


def merge_tastes(*tastes: UserTaste) -> UserTaste:
    """Merge multiple taste profiles, deduplicating and preserving order."""
    all_artists: list[str] = []
    all_genres: list[str] = []
    all_recent_artists: list[str] = []
    all_recent_tracks: list[str] = []

    seen_artists = set()
    seen_genres = set()
    seen_recent = set()
    seen_tracks = set()

    for taste in tastes:
        for a in taste.top_artists:
            norm = a.lower().strip()
            if norm not in seen_artists:
                seen_artists.add(norm)
                all_artists.append(a)

        for g in taste.top_genres:
            norm = g.lower().strip()
            if norm not in seen_genres:
                seen_genres.add(norm)
                all_genres.append(g)

        for a in taste.recent_artists:
            norm = a.lower().strip()
            if norm not in seen_recent:
                seen_recent.add(norm)
                all_recent_artists.append(a)

        for t in taste.recent_tracks:
            norm = t.lower().strip()
            if norm not in seen_tracks:
                seen_tracks.add(norm)
                all_recent_tracks.append(t)

    return UserTaste(
        top_artists=all_artists,
        top_genres=all_genres,
        recent_artists=all_recent_artists,
        recent_tracks=all_recent_tracks,
    )


def build_profile() -> UserTaste:
    """
    Build a merged taste profile from all available services.

    Gracefully skips any service that isn't configured.
    """
    tastes: list[UserTaste] = []

    # Spotify
    try:
        from profile.spotify import get_taste as spotify_taste
        taste = spotify_taste()
        tastes.append(taste)
        print(f"[Profile] Spotify: {len(taste.top_artists)} top artists loaded")
    except Exception as e:
        print(f"[Profile] Spotify skipped: {e}")

    # Last.fm
    try:
        from profile.lastfm import get_taste as lastfm_taste
        taste = lastfm_taste()
        tastes.append(taste)
        print(f"[Profile] Last.fm: {len(taste.top_artists)} top artists loaded")
    except Exception as e:
        print(f"[Profile] Last.fm skipped: {e}")

    # Tidal
    try:
        from profile.tidal import get_taste as tidal_taste
        taste = tidal_taste()
        tastes.append(taste)
        print(f"[Profile] Tidal: {len(taste.top_artists)} top artists loaded")
    except Exception as e:
        print(f"[Profile] Tidal skipped: {e}")

    if not tastes:
        print("[Profile] WARNING: No music services connected. Newsletter won't be personalized.")
        return UserTaste()

    merged = merge_tastes(*tastes)
    print(f"[Profile] Merged: {len(merged.top_artists)} unique artists, {len(merged.top_genres)} genres")
    return merged
