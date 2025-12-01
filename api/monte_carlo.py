"""
Monte Carlo Simulation Engine - Python Implementation
This is a reference implementation of the Monte Carlo simulation logic.
In production, the TypeScript implementation in /app/api/simulate/route.ts is used.
"""

import numpy as np
from typing import Dict, List, Tuple


class MonteCarloSimulator:
    """
    Geometric Brownian Motion simulator for financial risk analysis.
    
    The model follows: dS = μ*S*dt + σ*S*dW
    Where:
    - S: Stock price
    - μ: Drift (expected return)
    - σ: Volatility
    - dt: Time increment
    - dW: Wiener process increment
    """
    
    def __init__(self, drift: float = 0.05):
        """
        Initialize simulator with drift parameter.
        
        Args:
            drift: Expected annual return (default 5%)
        """
        self.drift = drift
        self.dt = 1 / 252  # Trading days per year
    
    def generate_paths(
        self,
        current_price: float,
        volatility: float,
        days: int,
        num_simulations: int
    ) -> Tuple[np.ndarray, Dict]:
        """
        Generate Monte Carlo paths using Geometric Brownian Motion.
        
        Args:
            current_price: Initial asset price
            volatility: Annual volatility (in percentage, e.g., 20 for 20%)
            days: Number of trading days to project
            num_simulations: Number of simulation paths
            
        Returns:
            Tuple of (paths array, statistics dictionary)
        """
        sqrt_dt = np.sqrt(self.dt)
        vol_decimal = volatility / 100
        
        # Initialize paths array
        paths = np.zeros((num_simulations, days + 1))
        paths[:, 0] = current_price
        
        # Generate random numbers for all simulations at once (vectorized)
        random_numbers = np.random.standard_normal((num_simulations, days))
        
        # Calculate paths using vectorized operations
        for day in range(days):
            drift_component = self.drift * paths[:, day] * self.dt
            volatility_component = vol_decimal * paths[:, day] * sqrt_dt * random_numbers[:, day]
            paths[:, day + 1] = paths[:, day] + drift_component + volatility_component
            # Prevent negative prices
            paths[:, day + 1] = np.maximum(paths[:, day + 1], 0)
        
        return paths, self._calculate_statistics(current_price, paths)
    
    def _calculate_statistics(self, current_price: float, paths: np.ndarray) -> Dict:
        """
        Calculate statistics from simulation paths.
        
        Args:
            current_price: Initial price
            paths: Array of simulated paths
            
        Returns:
            Dictionary with statistics
        """
        final_prices = paths[:, -1]
        
        mean_final = np.mean(final_prices)
        std_dev = np.std(final_prices)
        min_price = np.min(final_prices)
        max_price = np.max(final_prices)
        
        # Percentiles
        p5 = np.percentile(final_prices, 5)
        p95 = np.percentile(final_prices, 95)
        
        # Value at Risk (95% confidence)
        var_95_loss = current_price - p5
        var_95_pct = (var_95_loss / current_price) * 100
        
        # Expected return
        expected_return = ((mean_final - current_price) / current_price) * 100
        
        return {
            "initial_price": round(current_price, 2),
            "mean_final_price": round(mean_final, 2),
            "std_dev": round(std_dev, 2),
            "min_price": round(min_price, 2),
            "max_price": round(max_price, 2),
            "var_95_price": round(p5, 2),
            "var_95_loss": round(var_95_loss, 2),
            "var_95_pct": round(var_95_pct, 2),
            "percentile_5": round(p5, 2),
            "percentile_95": round(p95, 2),
            "expected_return": round(expected_return, 2),
        }
    
    def get_percentile_paths(self, paths: np.ndarray) -> Tuple[List, List, List]:
        """
        Calculate mean and percentile paths across all simulations.
        
        Args:
            paths: Array of simulated paths
            
        Returns:
            Tuple of (mean_path, p5_path, p95_path)
        """
        mean_path = np.mean(paths, axis=0).tolist()
        p5_path = np.percentile(paths, 5, axis=0).tolist()
        p95_path = np.percentile(paths, 95, axis=0).tolist()
        
        return mean_path, p5_path, p95_path


def simulate_risk(
    current_price: float,
    volatility: float,
    days: int,
    num_simulations: int
) -> Dict:
    """
    Main function to run Monte Carlo simulation.
    
    Args:
        current_price: Current asset price
        volatility: Annual volatility (%)
        days: Days to project
        num_simulations: Number of simulation paths
        
    Returns:
        Complete simulation results
    """
    simulator = MonteCarloSimulator()
    paths, stats = simulator.generate_paths(
        current_price, volatility, days, num_simulations
    )
    
    mean_path, p5_path, p95_path = simulator.get_percentile_paths(paths)
    
    return {
        "paths": paths.tolist(),
        "mean_path": mean_path,
        "percentile_5": p5_path,
        "percentile_95": p95_path,
        "statistics": stats,
    }
