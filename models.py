"""Shared data models for MusikUpdate."""

from pydantic import BaseModel


class Album(BaseModel):
    """An album from any source."""
    artist: str
    title: str
    score: float | None = None       # AOTY or Pitchfork score
    source: str = ""                  # "aoty", "pitchfork"
    genre: str = ""
    release_date: str = ""
    url: str = ""
    review_snippet: str = ""

    @property
    def display(self) -> str:
        score_str = f" ({self.score})" if self.score else ""
        return f"{self.artist} — *{self.title}*{score_str}"


class UserTaste(BaseModel):
    """Aggregated user taste profile."""
    top_artists: list[str] = []
    top_genres: list[str] = []
    recent_artists: list[str] = []
    recent_tracks: list[str] = []
