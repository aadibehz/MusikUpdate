"""
Album of the Year scraper using browser-use.

Fetches new releases and filters by user score >= configured minimum.
"""

import asyncio
import os
from pydantic import BaseModel

from browser_use import Agent, Browser
from config.settings import AOTY_MIN_SCORE, OPENAI_API_KEY


class AOTYAlbum(BaseModel):
    artist: str
    title: str
    user_score: float
    genre: str = ""
    release_date: str = ""
    url: str = ""


class AOTYAlbumList(BaseModel):
    albums: list[AOTYAlbum]


def _get_llm():
    """Get the LLM for browser-use. Defaults to gpt-4.1-mini."""
    if os.getenv("BROWSERUSE_API_KEY"):
        from browser_use.llm import ChatBrowserUse
        return ChatBrowserUse()

    from openai import OpenAI  # noqa: F401
    from browser_use.llm import ChatOpenAI
    return ChatOpenAI(model="gpt-4.1-mini", api_key=OPENAI_API_KEY)


async def fetch_new_releases(min_score: int = AOTY_MIN_SCORE) -> list[AOTYAlbum]:
    """Scrape AOTY for this week's new releases with user score >= min_score."""
    llm = _get_llm()
    browser = Browser()

    agent = Agent(
        task=f"""Go to albumoftheyear.org and find this week's new album releases.
For each album, extract: artist name, album title, user score, genre, release date, and URL.
Only include albums with a user score of {min_score} or higher.
Sort by user score descending. Return up to 20 albums.""",
        llm=llm,
        browser=browser,
        output_model_schema=AOTYAlbumList,
    )

    history = await agent.run()
    result = history.final_result()

    if result and isinstance(result, AOTYAlbumList):
        return [a for a in result.albums if a.user_score >= min_score]

    return []


async def fetch_highest_rated(min_score: int = AOTY_MIN_SCORE) -> list[AOTYAlbum]:
    """Scrape AOTY for highest-rated albums of the current year."""
    llm = _get_llm()
    browser = Browser()

    agent = Agent(
        task=f"""Go to albumoftheyear.org and find the highest rated albums of 2026
based on user scores. For each album, extract: artist name, album title,
user score, genre, release date, and URL.
Only include albums with a user score of {min_score} or higher.
Return up to 20 albums sorted by user score descending.""",
        llm=llm,
        browser=browser,
        output_model_schema=AOTYAlbumList,
    )

    history = await agent.run()
    result = history.final_result()

    if result and isinstance(result, AOTYAlbumList):
        return [a for a in result.albums if a.user_score >= min_score]

    return []


def get_new_releases(min_score: int = AOTY_MIN_SCORE) -> list[AOTYAlbum]:
    """Sync wrapper for fetch_new_releases."""
    return asyncio.run(fetch_new_releases(min_score))


def get_highest_rated(min_score: int = AOTY_MIN_SCORE) -> list[AOTYAlbum]:
    """Sync wrapper for fetch_highest_rated."""
    return asyncio.run(fetch_highest_rated(min_score))
