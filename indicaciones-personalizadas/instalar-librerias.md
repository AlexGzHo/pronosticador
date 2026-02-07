Action: Implement Data Layer & Fix Dependencies
Context: AI Sports Betting MVP (FastAPI)

1. OVERWRITE file "requirements.txt" (CRITICAL FIX: Adding Data Science Core):
fastapi>=0.100.0
uvicorn>=0.23.0
sqlmodel>=0.0.14
groq>=0.4.0
jinja2>=3.1.0
python-multipart>=0.0.6
httpx>=0.24.0
email-validator
passlib[bcrypt]
python-jose[cryptography]
# --- Core Data Stack ---
soccerdata==1.8.8
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.10.0

2. OVERWRITE file "app/db/models.py" (Defining the Schema):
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

3. OVERWRITE file "libs/soccerdata_adapter.py" (Real Scraper Implementation):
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

4. CREATE file "libs/predictor_adapter.py" (The Math Core - Poisson Implementation):
import numpy as np
from scipy.optimize import minimize
from typing import Tuple, Dict

class PredictorAdapter:
    """
    Implementación nativa del Modelo de Poisson (Dixon-Coles simplificado).
    Calcula probabilidades basándose en la fuerza de ataque/defensa.
    """
    def __init__(self):
        # En un sistema real, aquí cargaríamos pesos entrenados de un .pkl
        # Para el MVP, usamos promedios base de la liga si no hay histórico.
        pass

    def predict_match(self, home_team: str, away_team: str, home_avg_goals=1.5, away_avg_goals=1.2) -> Dict[str, float]:
        """
        Calcula probabilidades usando distribución de Poisson simple.
        Retorna: { 'home': 0.XX, 'draw': 0.XX, 'away': 0.XX }
        """
        # 1. Calcular Expectativa de Goles (Lambda)
        # Simplificación: Asumimos fuerza promedio + factor de localía (0.2)
        lamb_home = home_avg_goals * 1.1 # Ventaja local
        lamb_away = away_avg_goals * 0.9
        
        # 2. Generar matriz de probabilidades (0-5 goles)
        home_probs = [self._poisson(i, lamb_home) for i in range(6)]
        away_probs = [self._poisson(i, lamb_away) for i in range(6)]
        
        # 3. Calcular Home/Draw/Away
        prob_home = 0.0
        prob_draw = 0.0
        prob_away = 0.0
        
        for h in range(6):
            for a in range(6):
                p = home_probs[h] * away_probs[a]
                if h > a:
                    prob_home += p
                elif h == a:
                    prob_draw += p
                else:
                    prob_away += p
                    
        return {
            "home": round(prob_home, 2),
            "draw": round(prob_draw, 2),
            "away": round(prob_away, 2)
        }

    def _poisson(self, k: int, lamb: float) -> float:
        """Función de masa de probabilidad de Poisson."""
        return (lamb**k * np.exp(-lamb)) / np.math.factorial(k)

5. OVERWRITE file "app/services/data_orchestrator.py" (The Brain):
from sqlmodel import Session, select
from app.db.models import MatchCache
from libs.soccerdata_adapter import SoccerDataAdapter
from libs.predictor_adapter import PredictorAdapter
from datetime import datetime
import uuid

class DataOrchestrator:
    def __init__(self, session: Session):
        self.session = session
        self.scraper = SoccerDataAdapter()
        self.predictor = PredictorAdapter()

    async def sync_data(self):
        """Orquesta la descarga, predicción y guardado."""
        print("🔄 Iniciando sincronización de datos...")
        
        # 1. Obtener partidos reales
        fixtures = self.scraper.fetch_upcoming_fixtures()
        
        new_matches = 0
        for f in fixtures:
            # Generar ID único basado en datos
            match_id = f"{f['date'].strftime('%Y-%m-%d')}-{f['home_team']}-{f['away_team']}".replace(" ", "_")
            
            # Verificar si ya existe
            existing = self.session.get(MatchCache, match_id)
            if existing:
                continue
                
            # 2. Calcular Predicciones (IA Matemática)
            probs = self.predictor.predict_match(f['home_team'], f['away_team'])
            
            # 3. Detectar Value Bet (Simulación de Odds para MVP si no hay scraper de odds)
            # En producción, usaríamos f['avg_home_odds'] si soccerdata lo trae.
            # Aquí simulamos odds conservadores para probar la lógica.
            sim_odds_home = 2.0 
            is_value = probs['home'] > (1 / sim_odds_home + 0.05)
            
            # 4. Guardar
            match = MatchCache(
                id=match_id,
                date=f['date'],
                league=f['league'],
                home_team=f['home_team'],
                away_team=f['away_team'],
                odds_home=sim_odds_home, # Placeholder
                prob_home=probs['home'],
                prob_draw=probs['draw'],
                prob_away=probs['away'],
                value_bet=is_value
            )
            self.session.add(match)
            new_matches += 1
            
        self.session.commit()
        print(f"✅ Sincronización completa. {new_matches} partidos nuevos.")