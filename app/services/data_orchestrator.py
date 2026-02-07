from sqlmodel import Session
# from libs.soccerdata_adapter import SoccerDataAdapter
# from libs.predictor_adapter import PredictorAdapter
from app.db.models import MatchCache

class DataOrchestrator:
    def __init__(self, session: Session):
        self.session = session
        # self.soccer_data = SoccerDataAdapter()
        # self.predictor = PredictorAdapter()

    async def update_matches(self):
        # Implementation to fetch data from adapters and update MatchCache
        pass

    def get_upcoming_matches(self):
        # Implementation to query MatchCache
        pass
