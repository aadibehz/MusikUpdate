"""
Newsletter formatter.

Builds WhatsApp-friendly messages from curated album lists.
"""

from datetime import datetime

from models import Album


def format_friday(albums: list[tuple[Album, float]]) -> str:
    """Format the Friday new releases edition."""
    date = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"*MusikUpdate* — New Releases",
        f"_{date}_",
        "",
        "Fresh drops this Friday, tailored to your taste:",
        "",
    ]

    for i, (album, relevance) in enumerate(albums, 1):
        match_bar = _match_indicator(relevance)
        lines.append(f"{i}. {album.artist} — *{album.title}*")

        details = []
        if album.score is not None:
            label = "AOTY" if album.source == "aoty" else "P4K"
            details.append(f"{label}: {album.score}")
        if album.genre:
            details.append(album.genre)
        details.append(f"Match: {match_bar}")

        lines.append(f"   {' | '.join(details)}")

        if album.review_snippet:
            lines.append(f'   _"{album.review_snippet}"_')

        if album.url:
            lines.append(f"   {album.url}")
        lines.append("")

    lines.append("---")
    lines.append("_Curated from Pitchfork & AOTY based on your Spotify, Last.fm & Tidal_")

    return "\n".join(lines)


def format_monday(albums: list[tuple[Album, float]]) -> str:
    """Format the Monday weekly roundup edition."""
    date = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"*MusikUpdate* — Weekly Roundup",
        f"_{date}_",
        "",
        "Top picks to start your week:",
        "",
    ]

    for i, (album, relevance) in enumerate(albums, 1):
        match_bar = _match_indicator(relevance)
        lines.append(f"{i}. {album.artist} — *{album.title}*")

        details = []
        if album.score is not None:
            label = "AOTY" if album.source == "aoty" else "P4K"
            details.append(f"{label}: {album.score}")
        if album.genre:
            details.append(album.genre)
        details.append(f"Match: {match_bar}")

        lines.append(f"   {' | '.join(details)}")

        if album.review_snippet:
            lines.append(f'   _"{album.review_snippet}"_')

        if album.url:
            lines.append(f"   {album.url}")
        lines.append("")

    lines.append("---")
    lines.append("_Curated from Pitchfork & AOTY based on your Spotify, Last.fm & Tidal_")

    return "\n".join(lines)


def _match_indicator(score: float) -> str:
    """Visual match indicator for WhatsApp."""
    if score >= 70:
        return "HIGH"
    elif score >= 40:
        return "MED"
    else:
        return "low"
