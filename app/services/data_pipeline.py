import pandas as pd
import numpy as np
from typing import List, Dict, Any

# Biological limits for durian plants
DURIAN_LIMITS = {
    'temp_min': 15.0,
    'temp_max': 45.0,
    'moisture_min': 0.0,
    'moisture_max': 100.0
}

# Baselines used when data loss > 35%
BASELINE_DEFAULTS = {
    'ambient_temp': 28.0,
    'moisture': 60.0,
    'npk_n': 50.0,
    'npk_p': 20.0,
    'npk_k': 50.0,
    'soil_ph': 6.5
}

def clean_sensor_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleaning Layer: Filters out sensor spikes that exceed biological reality for durian plants.
    Replaces outliers with NaN so they are ignored in aggregations.
    """
    df_clean = df.copy()
    
    if 'ambient_temp' in df_clean.columns:
        mask = (df_clean['ambient_temp'] < DURIAN_LIMITS['temp_min']) | \
               (df_clean['ambient_temp'] > DURIAN_LIMITS['temp_max'])
        df_clean.loc[mask, 'ambient_temp'] = np.nan
        
    if 'moisture' in df_clean.columns:
        mask = (df_clean['moisture'] < DURIAN_LIMITS['moisture_min']) | \
               (df_clean['moisture'] > DURIAN_LIMITS['moisture_max'])
        df_clean.loc[mask, 'moisture'] = np.nan
        
    return df_clean

def process_telemetry_batch(records: List[Dict[str, Any]], expected_count: int) -> Dict[str, Any]:
    """
    Processes a batch of raw IoT sensor logs.
    
    Args:
        records: List of telemetry dictionaries (with timestamp, moisture, ambient_temp, etc.)
        expected_count: The expected number of packets in this batch (e.g., 60 for 1 ping/minute over an hour).
        
    Returns:
        Dictionary containing aggregated hourly mean and std, or fallback baselines if packet loss > 35%.
    """
    received_count = len(records)
    packet_loss = 0.0
    
    if expected_count > 0:
        packet_loss = max(0.0, (expected_count - received_count) / expected_count)
        
    if packet_loss > 0.35:
        # High packet loss -> Low Confidence flag and baseline defaults
        return {
            'status': 'Low Confidence',
            'packet_loss': packet_loss,
            'aggregations': {
                'ambient_temp_mean': BASELINE_DEFAULTS['ambient_temp'],
                'ambient_temp_std': 0.0,
                'moisture_mean': BASELINE_DEFAULTS['moisture'],
                'moisture_std': 0.0,
            }
        }
        
    if not records:
        return {'status': 'Empty', 'aggregations': {}}

    # Convert to DataFrame
    df = pd.DataFrame(records)
    
    # Apply Cleaning Layer
    df = clean_sensor_data(df)
    
    # Calculate aggregations (ignoring NaNs resulting from cleaning)
    aggregations = {}
    
    if 'ambient_temp' in df.columns:
        aggregations['ambient_temp_mean'] = df['ambient_temp'].mean(skipna=True)
        aggregations['ambient_temp_std'] = df['ambient_temp'].std(skipna=True)
        
    if 'moisture' in df.columns:
        aggregations['moisture_mean'] = df['moisture'].mean(skipna=True)
        aggregations['moisture_std'] = df['moisture'].std(skipna=True)
        
    # Replace NaNs in aggregations (e.g. if std is calculated on 1 item or all were filtered out)
    for key, val in aggregations.items():
        if pd.isna(val):
            aggregations[key] = 0.0 if 'std' in key else None
            
    return {
        'status': 'High Confidence',
        'packet_loss': packet_loss,
        'aggregations': aggregations
    }
