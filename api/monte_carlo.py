"""
Simulador de Riesgo Financiero - Análisis de Monte Carlo
Implementación en Python con lógica de Movimiento Browniano Geométrico

Este es un archivo de referencia. La API real está servida por Next.js en /app/api/simulate/route.ts
Se mantiene aquí para referencia y posible uso futuro con FastAPI.
"""

import numpy as np
from typing import Dict, List, Tuple


class MonteCarloSimulator:
    """
    Simulador de Monte Carlo usando Movimiento Browniano Geométrico para análisis de riesgo financiero.
    
    El modelo sigue: dS = μ*S*dt + σ*S*dW
    Donde:
    - S: Precio del activo
    - μ: Tendencia (rendimiento esperado)
    - σ: Volatilidad
    - dt: Incremento de tiempo
    - dW: Incremento del proceso de Wiener
    """
    
    def __init__(self, drift: float = 0.05):
        """
        Inicializa el simulador con parámetro de tendencia.
        
        Args:
            drift: Rendimiento anual esperado (por defecto 5%)
        """
        self.drift = drift
        self.dt = 1 / 252  # Días de trading por año
    
    def generar_caminos(
        self,
        precio_actual: float,
        volatilidad: float,
        dias: int,
        num_simulaciones: int
    ) -> Tuple[np.ndarray, Dict]:
        """
        Genera caminos de Monte Carlo usando Movimiento Browniano Geométrico.
        
        Args:
            precio_actual: Precio inicial del activo
            volatilidad: Volatilidad anual (en porcentaje, ej: 20 para 20%)
            dias: Número de días de trading a proyectar
            num_simulaciones: Número de caminos de simulación
            
        Returns:
            Tupla de (array de caminos, diccionario de estadísticas)
        """
        sqrt_dt = np.sqrt(self.dt)
        vol_decimal = volatilidad / 100
        
        # Inicializa array de caminos
        caminos = np.zeros((num_simulaciones, dias + 1))
        caminos[:, 0] = precio_actual
        
        # Genera números aleatorios para todas las simulaciones (vectorizado)
        numeros_aleatorios = np.random.standard_normal((num_simulaciones, dias))
        
        # Calcula caminos usando operaciones vectorizadas
        for dia in range(dias):
            componente_tendencia = self.drift * caminos[:, dia] * self.dt
            componente_volatilidad = vol_decimal * caminos[:, dia] * sqrt_dt * numeros_aleatorios[:, dia]
            caminos[:, dia + 1] = caminos[:, dia] + componente_tendencia + componente_volatilidad
            # Previene precios negativos
            caminos[:, dia + 1] = np.maximum(caminos[:, dia + 1], 0)
        
        return caminos, self._calcular_estadisticas(precio_actual, caminos)
    
    def _calcular_estadisticas(self, precio_actual: float, caminos: np.ndarray) -> Dict:
        """
        Calcula estadísticas a partir de los caminos de simulación.
        
        Args:
            precio_actual: Precio inicial
            caminos: Array de caminos simulados
            
        Returns:
            Diccionario con estadísticas
        """
        precios_finales = caminos[:, -1]
        
        media_final = np.mean(precios_finales)
        desv_std = np.std(precios_finales)
        precio_min = np.min(precios_finales)
        precio_max = np.max(precios_finales)
        
        # Percentiles
        p5 = np.percentile(precios_finales, 5)
        p95 = np.percentile(precios_finales, 95)
        
        # Value at Risk (95% confianza)
        var_95_perdida = precio_actual - p5
        var_95_pct = (var_95_perdida / precio_actual) * 100
        
        # Rendimiento esperado
        rendimiento_esperado = ((media_final - precio_actual) / precio_actual) * 100
        
        return {
            "precio_inicial": round(precio_actual, 2),
            "precio_promedio_final": round(media_final, 2),
            "desv_estandar": round(desv_std, 2),
            "precio_minimo": round(precio_min, 2),
            "precio_maximo": round(precio_max, 2),
            "var_95_precio": round(p5, 2),
            "var_95_perdida": round(var_95_perdida, 2),
            "var_95_porcentaje": round(var_95_pct, 2),
            "percentil_5": round(p5, 2),
            "percentil_95": round(p95, 2),
            "rendimiento_esperado": round(rendimiento_esperado, 2),
        }
    
    def obtener_caminos_percentil(self, caminos: np.ndarray) -> Tuple[List, List, List]:
        """
        Calcula caminos de media y percentiles en todas las simulaciones.
        
        Args:
            caminos: Array de caminos simulados
            
        Returns:
            Tupla de (camino_media, camino_p5, camino_p95)
        """
        camino_media = np.mean(caminos, axis=0).tolist()
        camino_p5 = np.percentile(caminos, 5, axis=0).tolist()
        camino_p95 = np.percentile(caminos, 95, axis=0).tolist()
        
        return camino_media, camino_p5, camino_p95


def simular_riesgo(
    precio_actual: float,
    volatilidad: float,
    dias: int,
    num_simulaciones: int
) -> Dict:
    """
    Función principal para ejecutar simulación de Monte Carlo.
    
    Args:
        precio_actual: Precio actual del activo
        volatilidad: Volatilidad anual (%)
        dias: Días a proyectar
        num_simulaciones: Número de caminos de simulación
        
    Returns:
        Resultados completos de la simulación
    """
    simulador = MonteCarloSimulator()
    caminos, estadisticas = simulador.generar_caminos(
        precio_actual, volatilidad, dias, num_simulaciones
    )
    
    camino_media, camino_p5, camino_p95 = simulador.obtener_caminos_percentil(caminos)
    
    return {
        "caminos": caminos.tolist(),
        "camino_media": camino_media,
        "percentil_5": camino_p5,
        "percentil_95": camino_p95,
        "estadisticas": estadisticas,
    }


# ============================================================================
# FastAPI Backend (referencia - no se ejecuta en Vercel)
# ============================================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Simulador de Riesgo Financiero",
    description="Simulación de Monte Carlo para análisis de riesgo financiero",
    version="1.0.0",
)


class SolicitudSimulacion(BaseModel):
    """Modelo de solicitud para simulación"""
    precio_actual: float = Field(..., gt=0, description="Precio actual del activo")
    volatilidad: float = Field(..., gt=0, description="Volatilidad anual en porcentaje")
    dias: int = Field(..., gt=0, description="Número de días de trading a proyectar")
    num_simulaciones: int = Field(..., gt=0, le=10000, description="Número de caminos de Monte Carlo")


class RespuestaSimulacion(BaseModel):
    """Modelo de respuesta para resultados de simulación"""
    caminos: list
    camino_media: list
    percentil_5: list
    percentil_95: list
    estadisticas: dict


@app.post("/simular", response_model=RespuestaSimulacion)
async def ejecutar_simulacion(solicitud: SolicitudSimulacion):
    """
    Ejecuta simulación de Monte Carlo para análisis de riesgo financiero.
    
    Retorna estadísticas incluyendo Value at Risk (VaR) con 95% de confianza.
    """
    try:
        resultado = simular_riesgo(
            precio_actual=solicitud.precio_actual,
            volatilidad=solicitud.volatilidad,
            dias=solicitud.dias,
            num_simulaciones=solicitud.num_simulaciones,
        )
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/salud")
async def verificar_salud():
    """Endpoint de verificación de salud"""
    return {"estado": "ok", "servicio": "Simulador de Riesgo Financiero"}
