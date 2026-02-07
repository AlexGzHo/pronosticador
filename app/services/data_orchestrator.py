from libs.soccerdata_adapter import SoccerDataAdapter
from libs.predictor_adapter import PredictorAdapter
from loguru import logger

class DataOrchestrator:
    def __init__(self):
        self.scraper = SoccerDataAdapter()
        self.predictor = PredictorAdapter()

    async def sync_data_test(self):
        """
        Flujo de Prueba de Integración:
        1. Descargar Fixture (SoccerData)
        2. Tomar los primeros 3 partidos
        3. Pasarlos por el Predictor
        """
        logger.info("🔄 Iniciando Test de Sincronización...")
        
        # 1. Obtener Partidos
        fixtures = self.scraper.get_fixtures()
        
        if not fixtures:
            return {"error": "No se pudieron descargar fixtures de SoccerData"}

        processed_matches = []
        logger.info(f"📅 Partidos encontrados: {len(fixtures)}. Procesando muestra...")

        # 2. Procesar muestra pequeña
        for match in fixtures[:3]: 
            home = match.get('home_team')
            away = match.get('away_team')
            date = match.get('date')

            # 3. Predecir
            prediction = self.predictor.predict_match(home, away, date)
            
            processed_matches.append({
                "match_info": match,
                "prediction_result": prediction
            })
            
        return processed_matches
