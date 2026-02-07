import numpy as np
from typing import Dict

class PredictorAdapter:
    """
    Implementación nativa del Modelo de Poisson.
    """
    def predict_match(self, home_team: str, away_team: str, home_avg_goals=1.5, away_avg_goals=1.2) -> Dict[str, float]:
        """
        Calcula probabilidades usando distribución de Poisson simple.
        Retorna: { 'home': 0.XX, 'draw': 0.XX, 'away': 0.XX }
        """
        # 1. Calcular Expectativa de Goles (Lambda)
        # Simplificación: Asumimos fuerza promedio + factor de localía (10%)
        lamb_home = home_avg_goals * 1.1 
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
