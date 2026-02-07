from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str

class MatchCache(SQLModel, table=True):
    id: str = Field(primary_key=True) # YYYY-MM-DD-HOME-AWAY
    date: datetime
    league: str
    home_team: str
    away_team: str
    odds_home: float
    odds_draw: float
    odds_away: float
    prob_home: float
    prob_draw: float
    prob_away: float
    value_bet: bool = False
    ai_analysis: Optional[str] = None
