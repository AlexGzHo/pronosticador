from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

class MatchCache(SQLModel, table=True):
    """
    Almacena partidos, odds y predicciones para evitar scraping en tiempo real.
    """
    id: str = Field(primary_key=True) # Formato: YYYY-MM-DD-HOME-AWAY
    date: datetime
    league: str
    home_team: str
    away_team: str
    
    # Odds de la casa de apuestas (Scraped)
    odds_home: float = Field(default=0.0)
    odds_draw: float = Field(default=0.0)
    odds_away: float = Field(default=0.0)
    
    # Probabilidades del Modelo (Calculated)
    prob_home: float = Field(default=0.0)
    prob_draw: float = Field(default=0.0)
    prob_away: float = Field(default=0.0)
    
    # Análisis de Valor
    value_bet: bool = Field(default=False)
    ev: float = Field(default=0.0) # Expected Value
    
    # IA Narrativa
    ai_analysis: Optional[str] = Field(default=None)

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
