from sqlmodel import Session
from app.db.models import MatchCache
from libs.soccerdata_adapter import SoccerDataAdapter
from libs.predictor_adapter import PredictorAdapter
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
            # Generar ID único
            match_id = f"{f['date'].strftime('%Y-%m-%d')}-{f['home_team']}-{f['away_team']}".replace(" ", "_")
            
            if self.session.get(MatchCache, match_id):
                continue
                
            # 2. Calcular Predicciones
            probs = self.predictor.predict_match(f['home_team'], f['away_team'])
            
            # 3. Guardar
            match = MatchCache(
                id=match_id,
                date=f['date'],
                league=f['league'],
                home_team=f['home_team'],
                away_team=f['away_team'],
                odds_home=2.0, # Placeholder MVP
                odds_draw=3.0,
                odds_away=3.5,
                prob_home=probs['home'],
                prob_draw=probs['draw'],
                prob_away=probs['away'],
                value_bet=(probs['home'] > 0.55) # Lógica simple MVP
            )
            self.session.add(match)
            new_matches += 1
            
        self.session.commit()
        print(f"✅ Sincronización completa. {new_matches} partidos nuevos.")
