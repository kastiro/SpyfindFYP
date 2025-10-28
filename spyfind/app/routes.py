"""FastAPI routes for Spyfind API."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    UserResponse, UserCreate,
    HashtagResponse, HashtagDetailResponse,
    TweetResponse, TweetCreate
)
from app import crud

router = APIRouter(prefix="/api", tags=["api"])


# ============================================================================
# USER ENDPOINTS
# ============================================================================

@router.get("/users", response_model=List[UserResponse])
def list_users(skip: int = Query(0), limit: int = Query(100), db: Session = Depends(get_db)):
    """Get all users."""
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID."""
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/users", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    existing_user = crud.get_user_by_username(db, user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    return crud.create_user(db, user)


# ============================================================================
# HASHTAG ENDPOINTS
# ============================================================================

@router.get("/hashtags", response_model=List[HashtagResponse])
def list_hashtags(skip: int = Query(0), limit: int = Query(100), db: Session = Depends(get_db)):
    """Get all hashtags."""
    hashtags = crud.get_hashtags(db, skip=skip, limit=limit)
    return hashtags


@router.get("/hashtags/search/{query}", response_model=List[HashtagResponse])
def search_hashtags(query: str, db: Session = Depends(get_db)):
    """Search hashtags by name."""
    hashtags = crud.search_hashtags(db, query)
    return hashtags


@router.get("/hashtags/{hashtag_id}", response_model=HashtagDetailResponse)
def get_hashtag(hashtag_id: int, db: Session = Depends(get_db)):
    """Get hashtag details with associated tweets."""
    hashtag = crud.get_hashtag(db, hashtag_id)
    if not hashtag:
        raise HTTPException(status_code=404, detail="Hashtag not found")
    return hashtag


@router.get("/hashtags/top/tweets")
def get_top_hashtags_tweets(limit: int = Query(10), db: Session = Depends(get_db)):
    """Get top hashtags sorted by number of tweets."""
    hashtags = crud.get_top_hashtags_by_tweets(db, limit=limit)
    return {"top_hashtags": hashtags}


@router.get("/hashtags/top/date")
def get_top_hashtags_date(limit: int = Query(10), db: Session = Depends(get_db)):
    """Get top hashtags sorted by creation date (newest first)."""
    hashtags = crud.get_top_hashtags_by_date(db, limit=limit)
    return {"top_hashtags": hashtags}


# ============================================================================
# TWEET ENDPOINTS
# ============================================================================

@router.get("/tweets", response_model=List[TweetResponse])
def list_tweets(skip: int = Query(0), limit: int = Query(100), db: Session = Depends(get_db)):
    """Get all tweets."""
    tweets = crud.get_tweets(db, skip=skip, limit=limit)
    return tweets


@router.get("/tweets/{tweet_id}", response_model=TweetResponse)
def get_tweet(tweet_id: int, db: Session = Depends(get_db)):
    """Get tweet details."""
    tweet = crud.get_tweet(db, tweet_id)
    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")
    return tweet


@router.post("/tweets", response_model=TweetResponse)
def create_tweet(tweet: TweetCreate, db: Session = Depends(get_db)):
    """
    Create a new tweet.

    Automatically extracts and creates hashtags from the tweet content.
    """
    # Verify user exists
    user = crud.get_user(db, tweet.author_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return crud.create_tweet(db, tweet)


@router.post("/tweets/{tweet_id}/like", response_model=TweetResponse)
def like_tweet(tweet_id: int, db: Session = Depends(get_db)):
    """Like a tweet (increment like count)."""
    tweet = crud.like_tweet(db, tweet_id)
    if not tweet:
        raise HTTPException(status_code=404, detail="Tweet not found")
    return tweet
