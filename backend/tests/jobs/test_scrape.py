"""Tests for the price scraping job, against the live stores."""

import httpx
from sqlmodel import Session, col, select

from app.jobs.scrape import scrape_prices
from app.models import Book, PriceHistory, PriceInterest
from app.models.types import StoreFront


def test_scrape_prices(session: Session, book: Book) -> None:
    """An active interest gets a new price saved."""
    session.merge(
        PriceInterest(
            isbn=book.isbn, storeFront=StoreFront.BARNES_AND_NOBLE, active=True
        )
    )
    session.commit()

    query = (
        select(PriceHistory)
        .where(PriceHistory.isbn == book.isbn)
        .order_by(col(PriceHistory.timestamp))
    )
    before = session.exec(query).all()
    with httpx.Client(timeout=20) as client:
        scrape_prices(session, client)
    after = session.exec(query).all()

    assert len(after) == len(before) + 1
    assert after[-1].priceCents > 0
