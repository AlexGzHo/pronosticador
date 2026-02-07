import soccerdata
import pandas as pd
from loguru import logger

class SoccerDataAdapter:
    def __init__(self, seasons=['2324']):
        # Ligas soportadas por el sistema
        self.leagues = [
            'ENG-Premier League', 
            'ESP-La Liga', 
            'ITA-Serie A', 
            'GER-Bundesliga', 
            'FRA-Ligue 1'
        ]
        self.seasons = seasons
        logger.info(f"Inicializando SoccerData para: {self.leagues}")

    def get_fixtures(self):
        """Descarga el calendario de partidos."""
        try:
            # Usamos directorio por defecto
            fbref = soccerdata.FBref(leagues=self.leagues, seasons=self.seasons)
            schedule = fbref.read_schedule()
            # Convertir a lista de dicts para desacoplar Pandas del resto de la app
            return schedule.reset_index().to_dict(orient='records')
        except Exception as e:
            logger.error(f"Error descargando fixture: {e}")
            logger.warning("⚠️ Activando MOCK DATA para validar integración...")
            # Fallback para probar el pipeline incluso si FBref bloquea
            import pandas as pd
            return [
                {"home_team": "Manchester City", "away_team": "Liverpool", "date": pd.Timestamp("2024-05-15"), "league": "ENG-Premier League"},
                {"home_team": "Real Madrid", "away_team": "Barcelona", "date": pd.Timestamp("2024-05-20"), "league": "ESP-La Liga"}
            ]
