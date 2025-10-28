"""CRUD operations for database models."""
import re
import random
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import User, Tweet, Hashtag
from app.schemas import UserCreate, TweetCreate


def get_user(db: Session, user_id: int) -> Optional[User]:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """Get all users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate) -> User:
    """Create a new user."""
    db_user = User(
        username=user.username,
        display_name=user.display_name,
        bio=user.bio,
        location=user.location,
        followers_count=user.followers_count,
        following_count=user.following_count,
        retweets_count=user.retweets_count if hasattr(user, 'retweets_count') and user.retweets_count else random.randint(0, 500)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_hashtag(db: Session, hashtag_id: int) -> Optional[Hashtag]:
    """Get hashtag by ID."""
    return db.query(Hashtag).filter(Hashtag.id == hashtag_id).first()


def get_hashtag_by_name(db: Session, name: str) -> Optional[Hashtag]:
    """Get hashtag by name."""
    return db.query(Hashtag).filter(func.lower(Hashtag.name) == func.lower(name)).first()


def get_hashtags(db: Session, skip: int = 0, limit: int = 100) -> List[Hashtag]:
    """Get all hashtags with pagination."""
    return db.query(Hashtag).offset(skip).limit(limit).all()


def create_hashtag(db: Session, name: str) -> Hashtag:
    """Create a new hashtag (or return existing one)."""
    # Check if hashtag already exists (case-insensitive)
    existing = get_hashtag_by_name(db, name)
    if existing:
        return existing

    db_hashtag = Hashtag(name=name)
    db.add(db_hashtag)
    db.commit()
    db.refresh(db_hashtag)
    return db_hashtag


def search_hashtags(db: Session, query: str) -> List[Hashtag]:
    """Search hashtags by name (case-insensitive)."""
    return db.query(Hashtag).filter(
        Hashtag.name.ilike(f"%{query}%")
    ).all()


def get_tweet(db: Session, tweet_id: int) -> Optional[Tweet]:
    """Get tweet by ID."""
    return db.query(Tweet).filter(Tweet.id == tweet_id).first()


def get_tweets(db: Session, skip: int = 0, limit: int = 100) -> List[Tweet]:
    """Get all tweets with pagination."""
    return db.query(Tweet).offset(skip).limit(limit).all()


def extract_hashtags(content: str) -> List[str]:
    """Extract hashtags from tweet content."""
    # Find all words starting with #
    hashtags = re.findall(r'#(\w+)', content)
    return list(set(hashtags))  # Remove duplicates


def create_tweet(db: Session, tweet: TweetCreate) -> Tweet:
    """
    Create a new tweet and automatically create/associate hashtags.

    This function:
    1. Creates the tweet
    2. Extracts hashtags from content
    3. Creates new hashtags if they don't exist
    4. Associates hashtags with the tweet
    5. Adds random realistic likes and retweets
    """
    # Create the tweet with random likes and retweets
    db_tweet = Tweet(
        content=tweet.content,
        author_id=tweet.author_id,
        likes_count=random.randint(0, 500),
        retweets_count=random.randint(0, 200)
    )
    db.add(db_tweet)
    db.flush()  # Flush to get the tweet ID without committing

    # Extract and process hashtags
    hashtag_names = extract_hashtags(tweet.content)
    for hashtag_name in hashtag_names:
        # Create or get hashtag
        hashtag = get_hashtag_by_name(db, hashtag_name)
        if not hashtag:
            hashtag = create_hashtag(db, hashtag_name)

        # Associate with tweet
        if hashtag not in db_tweet.hashtags:
            db_tweet.hashtags.append(hashtag)

    db.commit()
    db.refresh(db_tweet)
    return db_tweet


def like_tweet(db: Session, tweet_id: int) -> Optional[Tweet]:
    """Increment like count for a tweet."""
    tweet = get_tweet(db, tweet_id)
    if tweet:
        tweet.likes_count += 1
        db.commit()
        db.refresh(tweet)
    return tweet


def get_tweets_by_hashtag(db: Session, hashtag_id: int) -> List[Tweet]:
    """Get all tweets for a specific hashtag."""
    hashtag = get_hashtag(db, hashtag_id)
    if not hashtag:
        return []
    return hashtag.tweets


def get_top_hashtags_by_tweets(db: Session, limit: int = 10) -> List[dict]:
    """Get hashtags sorted by number of tweets (most tweets first)."""
    from sqlalchemy import func as sql_func

    results = db.query(
        Hashtag.id,
        Hashtag.name,
        Hashtag.created_at,
        sql_func.count(Tweet.id).label('tweet_count')
    ).outerjoin(
        Hashtag.tweets
    ).group_by(
        Hashtag.id, Hashtag.name, Hashtag.created_at
    ).order_by(
        sql_func.count(Tweet.id).desc()
    ).limit(limit).all()

    return [
        {
            'id': r[0],
            'name': r[1],
            'created_at': r[2],
            'tweet_count': r[3]
        }
        for r in results
    ]


def get_top_hashtags_by_date(db: Session, limit: int = 10) -> List[dict]:
    """Get hashtags sorted by creation date (newest first)."""
    results = db.query(
        Hashtag.id,
        Hashtag.name,
        Hashtag.created_at,
        func.count(Tweet.id).label('tweet_count')
    ).outerjoin(
        Hashtag.tweets
    ).group_by(
        Hashtag.id, Hashtag.name, Hashtag.created_at
    ).order_by(
        Hashtag.created_at.desc()
    ).limit(limit).all()

    return [
        {
            'id': r[0],
            'name': r[1],
            'created_at': r[2],
            'tweet_count': r[3]
        }
        for r in results
    ]
