"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class UserBase(BaseModel):
    """Base user schema."""
    username: str
    display_name: str
    bio: Optional[str] = ""
    location: Optional[str] = ""
    url: Optional[str] = ""
    followers_count: int = 0
    following_count: int = 0
    posts_count: int = 0
    likes_count: int = 0
    listed_count: int = 0
    retweets_count: int = 0
    profile_color: str = "#1da1f2"
    banner_color: str = "#ffffff"


class UserCreate(UserBase):
    """Schema for creating a user."""
    pass


class UserResponse(UserBase):
    """Schema for user response."""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class HashtagBase(BaseModel):
    """Base hashtag schema."""
    name: str


class HashtagCreate(HashtagBase):
    """Schema for creating a hashtag."""
    pass


class HashtagResponse(HashtagBase):
    """Schema for hashtag response."""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TweetBase(BaseModel):
    """Base tweet schema."""
    content: str
    author_id: int
    likes_count: int = 0
    retweets_count: int = 0
    comments_count: int = 0


class TweetCreate(BaseModel):
    """Schema for creating a tweet with optional hashtags."""
    content: str
    author_id: int


class TweetResponse(TweetBase):
    """Schema for tweet response with relationships."""
    id: int
    created_at: datetime
    author: UserResponse
    hashtags: List[HashtagResponse]

    class Config:
        from_attributes = True


class HashtagDetailResponse(HashtagResponse):
    """Schema for detailed hashtag response with tweets."""
    tweets: List[TweetResponse]

    class Config:
        from_attributes = True


class RepostCreate(BaseModel):
    """Schema for creating a repost."""
    user_id: int
    original_tweet_id: int


class RepostResponse(BaseModel):
    """Schema for repost response."""
    id: int
    user_id: int
    original_tweet_id: int
    created_at: datetime
    user: UserResponse
    original_tweet: TweetResponse

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    """Schema for creating a comment."""
    content: str
    tweet_id: int
    user_id: int


class CommentResponse(BaseModel):
    """Schema for comment response."""
    id: int
    content: str
    tweet_id: int
    user_id: int
    created_at: datetime
    user: UserResponse

    class Config:
        from_attributes = True
