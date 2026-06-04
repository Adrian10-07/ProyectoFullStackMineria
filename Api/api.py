from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import duckdb
import joblib
import pandas as pd
from fastapi.middleware.cors import CORSMiddleware
import os

# 1. Configurar rutas para que busque EXACTAMENTE en la carpeta actual
API_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(API_DIR)

# La base de datos sigue estando afuera, en la carpeta principal
DB_PATH = os.path.join(ROOT_DIR, './nba_warehouse.duckdb')

# Los modelos ahora están adentro de la carpeta Api
SCALER_PATH = os.path.join(API_DIR, 'scaler_nba.joblib')
CLF_PATH = os.path.join(API_DIR, 'modelo_clasificacion.joblib')
REG_PATH = os.path.join(API_DIR, 'modelo_regresion.joblib')

app = FastAPI(title="NBA Predictor API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Cargando modelos de Machine Learning...")
try:
    scaler = joblib.load(SCALER_PATH)
    modelo_clf = joblib.load(CLF_PATH)
    modelo_reg = joblib.load(REG_PATH)
    print("✅ ¡Modelos cargados correctamente!")
except Exception as e:
    print(f"❌ ERROR CRÍTICO al cargar modelos: {e}")
    print(f"Verifica que los archivos .joblib estén en esta ruta: {API_DIR}")

def get_db_connection():
    # Usamos la ruta absoluta para la base de datos
    return duckdb.connect(DB_PATH)

# Modelo de datos para la petición de predicción
class MatchupRequest(BaseModel):
    is_home: int
    fg_pct: float
    fg3_pct: float
    ft_pct: float
    reb: int
    ast: int
    stl: int
    blk: int
    tov: int
    pf: int

@app.get("/")
def read_root():
    return {"mensaje": "API de Minería de Datos NBA activa. Ve a /docs para la documentación."}

@app.get("/api/equipos")
def obtener_equipos():
    """Devuelve la lista de equipos desde el Data Warehouse para poblar selectores en el UI."""
    conn = get_db_connection()
    equipos = conn.execute("SELECT TEAM_ID, TEAM_ABBREVIATION, TEAM_NAME FROM Dim_Team ORDER BY TEAM_NAME").fetchdf()
    conn.close()
    return equipos.to_dict(orient="records")

@app.get("/api/metricas-generales")
def obtener_metricas():
    """Endpoint para alimentar los gráficos principales del dashboard."""
    conn = get_db_connection()
    metricas = conn.execute("""
        SELECT 
            t.TEAM_ABBREVIATION, 
            AVG(f.PTS) as AVG_PTS, 
            AVG(f.FG_PCT) as AVG_FG_PCT 
        FROM Fact_GameStats f
        JOIN Dim_Team t ON f.TEAM_ID = t.TEAM_ID
        GROUP BY t.TEAM_ABBREVIATION
        ORDER BY AVG_PTS DESC
        LIMIT 10
    """).fetchdf()
    conn.close()
    return metricas.to_dict(orient="records")

@app.get("/api/promedios/{team_id}")
def obtener_promedios_equipo(team_id: int):
    """Devuelve los promedios históricos de un equipo para auto-llenar el formulario."""
    conn = get_db_connection()
    # Calculamos los promedios de todas las métricas para ese equipo
    query = f"""
        SELECT 
            AVG(FG_PCT) as fg_pct,
            AVG(FG3_PCT) as fg3_pct,
            AVG(FT_PCT) as ft_pct,
            AVG(REB) as reb,
            AVG(AST) as ast,
            AVG(STL) as stl,
            AVG(BLK) as blk,
            AVG(TOV) as tov,
            AVG(PF) as pf
        FROM Fact_GameStats
        WHERE TEAM_ID = {team_id}
    """
    promedios = conn.execute(query).fetchdf()
    conn.close()
    
    if promedios.empty:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
        
    # Devolvemos el primer registro convertido a diccionario
    return promedios.iloc[0].to_dict()

@app.post("/api/predecir")
def predecir_partido(stats: MatchupRequest):
    """Recibe estadísticas de un equipo y devuelve la predicción de victoria y margen de puntos."""
    try:
        # 1. Crear el DataFrame forzando los nombres de columnas EN MAYÚSCULAS
        # para que coincidan exactamente con cómo se entrenó el modelo.
        datos_diccionario = {
            'IS_HOME': [stats.is_home],
            'FG_PCT': [stats.fg_pct],
            'FG3_PCT': [stats.fg3_pct],
            'FT_PCT': [stats.ft_pct],
            'REB': [stats.reb],
            'AST': [stats.ast],
            'STL': [stats.stl],
            'BLK': [stats.blk],
            'TOV': [stats.tov],
            'PF': [stats.pf]
        }
        input_data = pd.DataFrame(datos_diccionario)
        
        # 2. Escalar los datos
        input_scaled = scaler.transform(input_data)
        
        # 3. Predicción de Clasificación (Probabilidad de Ganar)
        probabilidad = modelo_clf.predict_proba(input_scaled)[0][1]
        
        # 4. Predicción de Regresión (Margen de puntos esperado)
        margen = modelo_reg.predict(input_scaled)[0]
        
        return {
            "probabilidad_victoria": round(probabilidad * 100, 2),
            "margen_puntos_proyectado": round(margen, 1),
            "pronostico": "Victoria" if probabilidad > 0.5 else "Derrota"
        }
    except Exception as e:
        # Esto imprimirá el error exacto en tu terminal para poder depurar si falla
        print(f"Error en predicción: {e}") 
        raise HTTPException(status_code=500, detail=str(e))
    
    