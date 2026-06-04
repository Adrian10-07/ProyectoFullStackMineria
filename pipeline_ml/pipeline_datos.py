import pandas as pd
import numpy as np

# 1. Cargar el dataset crudo
df = pd.read_csv('datos/dataset_crudo_nba.csv')

# 2. Limpieza básica
# Llenar valores nulos (hay 1 nulo en FT_PCT según el escaneo)
df.fillna(0, inplace=True)

# Convertir GAME_DATE a tipo fecha real
df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'])

# 3. Variable Objetivo para Clasificación (Predecir victoria)
# Mapeamos W -> 1 y L -> 0
df['TARGET_WIN'] = df['WL'].map({'W': 1, 'L': 0})

# 4. Determinar si el equipo jugó de Local o Visitante
# En la columna MATCHUP, si tiene '@' es visitante, si tiene 'vs.' es local
df['IS_HOME'] = df['MATCHUP'].apply(lambda x: 1 if 'vs.' in x else 0)

# Guardamos el dataset limpio temporalmente
df.to_csv('dataset_limpio_nba.csv', index=False)
print("¡Preprocesamiento completado!")