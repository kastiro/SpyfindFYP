"""SQLAlchemy ORM Models for Spyfind."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Table, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

# Association table for many-to-many relationship between tweets and hashtags
tweet_hashtag_association = Table(
    'tweet_hashtag',
    Base.metadata,
    Column('tweet_id', Integer, ForeignKey('tweets.id', ondelete='CASCADE')),
    Column('hashtag_id', Integer, ForeignKey('hashtags.id', ondelete='CASCADE'))
)


class User(Base):
    """User model representing a Twitter/X user."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    display_name = Column(String, nullable=False)
    bio = Column(Text, default="")
    location = Column(String, default="")
    followers_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    retweets_count = Column(Integer, default=0)  # Total retweets from this user
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    tweets = relationship("Tweet", back_populates="author")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


class Hashtag(Base):
    """Hashtag model representing a searchable hashtag."""
    __tablename__ = "hashtags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    tweets = relationship(
        "Tweet",
        secondary=tweet_hashtag_association,
        back_populates="hashtags"
    )

    def __repr__(self):
        return f"<Hashtag(id={self.id}, name={self.name})>"


class Tweet(Base):
    """Tweet model representing a single tweet/post."""
    __tablename__ = "tweets"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    likes_count = Column(Integer, default=0)
    retweets_count = Column(Integer, default=0)  # Number of times retweeted

    # Relationships
    author = relationship("User", back_populates="tweets")
    hashtags = relationship(
        "Hashtag",
        secondary=tweet_hashtag_association,
        back_populates="tweets"
    )

    def __repr__(self):
        return f"<Tweet(id={self.id}, author_id={self.author_id})>"
