import soccerdata
import pandas as pd
from typing import List, Dict
import logging
import os
from datetime import timedelta

# Silenciar logs ruidosos de librerías externas
logging.getLogger("soccerdata").setLevel(logging.WARNING)

class SoccerDataAdapter:
    def __init__(self, data_dir: str = "data_cache"):
        os.makedirs(data_dir, exist_ok=True)
        # Usamos FBref para fixtures y resultados (Top 5 ligas europeas)
        self.leagues = ["ENG-Premier League", "ESP-La Liga", "ITA-Serie A", "GER-Bundesliga", "FRA-Ligue 1"]
        self.scraper = soccerdata.FBref(leagues=self.leagues, data_dir=data_dir)

    def fetch_upcoming_fixtures(self, days_ahead: int = 7) -> List[Dict]:
        """Descarga fixtures de la próxima semana."""
        try:
            print(f"⚽ [SoccerData] Buscando partidos para los próximos {days_ahead} días...")
            schedule = self.scraper.read_schedule()
            schedule = schedule.reset_index()
            schedule['date'] = pd.to_datetime(schedule['date'])
            
            # Filtro de tiempo: Desde hoy hasta X días
            now = pd.Timestamp.now().normalize()
            limit = now + timedelta(days=days_ahead)
            
            mask = (schedule['date'] >= now) & (schedule['date'] <= limit)
            upcoming = schedule[mask].copy()
            
            # Limpieza y formateo para SQLModel
            upcoming = upcoming.rename(columns={'home_team': 'home_team', 'away_team': 'away_team'})
            
            # Retornar lista de diccionarios
            return upcoming.to_dict(orient="records")
        except Exception as e:
            print(f"❌ [SoccerData] Error: {e}")
            return []
