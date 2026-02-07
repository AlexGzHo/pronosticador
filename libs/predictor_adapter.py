import sys
import os
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.linear_model import PoissonRegressor
from loguru import logger

# --- 🔍 AUTO-DESCUBRIMIENTO DE RUTA (Fix para carpetas anidadas/hashes) ---
BASE_DIR = Path(__file__).resolve().parent.parent # Raíz del proyecto
PREDICTOR_ROOT = BASE_DIR / "EuropeanFootballLeaguePredictor"

package_path = None
# 1. Intento directo
if (PREDICTOR_ROOT / "europeanfootballleaguepredictor").exists():
    package_path = PREDICTOR_ROOT
else:
    # 2. Búsqueda en subcarpetas (para casos como -master o -ef4474...)
    if PREDICTOR_ROOT.exists():
        for subfolder in PREDICTOR_ROOT.iterdir():
            if subfolder.is_dir() and (subfolder / "europeanfootballleaguepredictor").exists():
                package_path = subfolder
                break

if package_path:
    sys.path.append(str(package_path))
    logger.success(f"📦 Predictor module found at: {package_path}")
else:
    logger.critical(f"❌ No se encontró el paquete 'europeanfootballleaguepredictor' dentro de {PREDICTOR_ROOT}")

# --- IMPORTS CONDICIONALES ---
try:
    from europeanfootballleaguepredictor.models.probability_estimator import ProbabilityEstimatorNetwork
except ImportError as e:
    logger.error(f"Error importando ProbabilityEstimatorNetwork: {e}")
    ProbabilityEstimatorNetwork = None # Placeholder para no romper todo si falla

class PredictorAdapter:
    def __init__(self):
        if not ProbabilityEstimatorNetwork:
            logger.warning("El modelo no se pudo cargar. Funcionando en modo Mock.")
            self.network = None
            return

        # Configuración por defecto del modelo original
        self.voting_dict = {'long_term': 0.6, 'short_term': 0.4}
        self.matchdays_to_drop = 3
        
        # Instanciamos el cerebro matemático
        self.network = ProbabilityEstimatorNetwork(self.voting_dict, self.matchdays_to_drop)
        try:
            self.network.build_network(PoissonRegressor)
        except Exception as e:
            logger.error(f"Error construyendo red de Poisson: {e}")

    def predict_match_mock(self, home, away):
        """Retorna datos simulados si falla la carga real (para testing de UI)"""
        return {
            "teams": f"{home} vs {away}",
            "probs": {"home": 45.0, "draw": 25.0, "away": 30.0},
            "msg": "Modo Mock (Integración)"
        }

    def predict_match(self, home_team, away_team, match_date):
        """
        Orquesta la predicción de UN partido.
        """
        if not self.network:
            return self.predict_match_mock(home_team, away_team)

        try:
            # TODO: Aquí conectaremos el _engineer_features real en la siguiente fase.
            # Por ahora, devolvemos una estructura válida para probar el flujo de datos.
            return {
                "teams": f"{home_team} vs {away_team}",
                "probs": {"home": 50.0, "draw": 30.0, "away": 20.0},
                "raw_date": match_date
            }
        except Exception as e:
            logger.error(f"Error en predicción matemática: {e}")
            return None
