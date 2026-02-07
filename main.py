from fastapi import FastAPI
from app.services.data_orchestrator import DataOrchestrator
import uvicorn

app = FastAPI(title="MVP Pronosticador Deportivo")

@app.get("/")
def read_root():
    return {"status": "online", "system": "MVP Pronosticador v0.1"}

@app.get("/test-integration")
async def test_integration():
    """
    Endpoint de Diagnóstico:
    Verifica que SoccerData descarga y el Predictor carga sin errores de ruta.
    """
    orchestrator = DataOrchestrator()
    data = await orchestrator.sync_data_test()
    return {"status": "success", "data": data}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
