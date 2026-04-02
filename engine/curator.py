"""
Curator engine.

Scores new releases against the user's taste profile and ranks them.
"""

from models import Album, UserTaste
from sources.aoty import AOTYAlbum
from sources.pitchfork import PitchforkReview


def _normalize(name: str) -> str:
    """Lowercase and strip for fuzzy matching."""
    return name.lower().strip()


def _artist_match_score(artist: str, taste: UserTaste) -> float:
    """Score 0-1 based on how well an artist matches user taste."""
    norm = _normalize(artist)
    top_norm = [_normalize(a) for a in taste.top_artists]
    recent_norm = [_normalize(a) for a in taste.recent_artists]

    # Direct match in top artists = highest relevance
    if norm in top_norm:
        rank = top_norm.index(norm)
        return 1.0 - (rank / len(top_norm)) * 0.3  # 0.7-1.0

    # Direct match in recent listening
    if norm in recent_norm:
        rank = recent_norm.index(norm)
        return 0.5 - (rank / len(recent_norm)) * 0.2  # 0.3-0.5

    return 0.0


def _genre_match_score(genre: str, taste: UserTaste) -> float:
    """Score 0-1 based on genre overlap."""
    if not genre or not taste.top_genres:
        return 0.1  # small default so unknown genres aren't fully penalized

    norm = _normalize(genre)
    for i, g in enumerate(taste.top_genres):
        if _normalize(g) in norm or norm in _normalize(g):
            return 0.8 - (i / len(taste.top_genres)) * 0.4
    return 0.0


def score_album(album: Album, taste: UserTaste) -> float:
    """
    Compute a relevance score (0-100) for an album given user taste.

    Factors:
    - Artist match (40% weight)
    - Genre match (30% weight)
    - Source score / critical acclaim (30% weight)
    """
    artist_score = _artist_match_score(album.artist, taste)
    genre_score = _genre_match_score(album.genre, taste)

    # Normalize source score to 0-1 range
    if album.source == "pitchfork" and album.score is not None:
        source_score = album.score / 10.0  # Pitchfork is out of 10
    elif album.source == "aoty" and album.score is not None:
        source_score = album.score / 100.0  # AOTY is out of 100
    else:
        source_score = 0.5

    relevance = (artist_score * 0.4) + (genre_score * 0.3) + (source_score * 0.3)
    return round(relevance * 100, 1)


def aoty_to_album(a: AOTYAlbum) -> Album:
    return Album(
        artist=a.artist,
        title=a.title,
        score=a.user_score,
        source="aoty",
        genre=a.genre,
        release_date=a.release_date,
        url=a.url,
    )


def pitchfork_to_album(r: PitchforkReview) -> Album:
    return Album(
        artist=r.artist,
        title=r.title,
        score=r.score,
        source="pitchfork",
        genre=r.genre,
        url=r.url,
        review_snippet=r.review_snippet,
    )


def curate(
    aoty_albums: list[AOTYAlbum],
    pitchfork_reviews: list[PitchforkReview],
    taste: UserTaste,
    max_results: int = 10,
) -> list[tuple[Album, float]]:
    """
    Merge albums from all sources, score against taste, return ranked list.

    Returns list of (Album, relevance_score) tuples sorted by relevance.
    """
    albums: list[Album] = []

    # Convert sources to unified Album model
    for a in aoty_albums:
        albums.append(aoty_to_album(a))
    for r in pitchfork_reviews:
        albums.append(pitchfork_to_album(r))

    # Deduplicate by artist+title
    seen = set()
    unique: list[Album] = []
    for album in albums:
        key = (_normalize(album.artist), _normalize(album.title))
        if key not in seen:
            seen.add(key)
            unique.append(album)

    # Score and rank
    scored = [(album, score_album(album, taste)) for album in unique]
    scored.sort(key=lambda x: x[1], reverse=True)

    return scored[:max_results]
