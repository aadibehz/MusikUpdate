"""
Pitchfork scraper using browser-use.

Fetches latest reviews and notable new music coverage.
"""

import asyncio
from pydantic import BaseModel

from browser_use import Agent, Browser
from config.settings import ANTHROPIC_API_KEY


class PitchforkReview(BaseModel):
    artist: str
    title: str
    score: float
    genre: str = ""
    best_new_music: bool = False
    review_snippet: str = ""
    url: str = ""


class PitchforkReviewList(BaseModel):
    reviews: list[PitchforkReview]


def _get_llm():
    """Get the LLM for browser-use. Uses Claude Sonnet via Anthropic."""
    from browser_use.llm import ChatAnthropic
    return ChatAnthropic(model="claude-sonnet-4-6", api_key=ANTHROPIC_API_KEY)


async def fetch_latest_reviews() -> list[PitchforkReview]:
    """Scrape Pitchfork for the latest album reviews."""
    llm = _get_llm()
    browser = Browser()

    agent = Agent(
        task="""Go to pitchfork.com and find the latest album reviews from the past week.
For each review, extract: artist name, album title, score (out of 10),
genre, whether it received Best New Music, a one-sentence review snippet, and URL.
Return up to 15 reviews sorted by score descending.""",
        llm=llm,
        browser=browser,
        output_model_schema=PitchforkReviewList,
    )

    history = await agent.run()
    result = history.final_result()

    if result and isinstance(result, PitchforkReviewList):
        return result.reviews

    return []


async def fetch_best_new_music() -> list[PitchforkReview]:
    """Scrape Pitchfork for Best New Music picks."""
    llm = _get_llm()
    browser = Browser()

    agent = Agent(
        task="""Go to pitchfork.com and find the most recent Best New Music picks.
For each, extract: artist name, album title, score, genre,
a one-sentence review snippet, and URL. Return up to 10 picks.""",
        llm=llm,
        browser=browser,
        output_model_schema=PitchforkReviewList,
    )

    history = await agent.run()
    result = history.final_result()

    if result and isinstance(result, PitchforkReviewList):
        return [r for r in result.reviews]

    return []


def get_latest_reviews() -> list[PitchforkReview]:
    """Sync wrapper."""
    return asyncio.run(fetch_latest_reviews())


def get_best_new_music() -> list[PitchforkReview]:
    """Sync wrapper."""
    return asyncio.run(fetch_best_new_music())
