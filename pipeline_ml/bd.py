import duckdb
import pandas as pd

# Conectarse a DuckDB (crea el archivo si no existe)
conn = duckdb.connect('./nba_warehouse.duckdb')

# Cargar el DataFrame limpio a la memoria de DuckDB
df_limpio = pd.read_csv('datos/dataset_limpio_nba.csv')
conn.register('df_view', df_limpio)

print("Construyendo el Data Warehouse...")

# 1. Crear Dimensión de Equipos (Dim_Team)
conn.execute("""
    CREATE TABLE IF NOT EXISTS Dim_Team AS
    SELECT DISTINCT 
        TEAM_ID, 
        TEAM_ABBREVIATION, 
        TEAM_NAME 
    FROM df_view;
""")

# 2. Crear Dimensión de Tiempo (Dim_Time)
# Extraemos mes y año para permitir agrupaciones OLAP (Drill-down)
conn.execute("""
    CREATE TABLE IF NOT EXISTS Dim_Time AS
    SELECT DISTINCT 
        GAME_DATE,
        SEASON_ID,
        EXTRACT(MONTH FROM CAST(GAME_DATE AS DATE)) as GAME_MONTH,
        EXTRACT(YEAR FROM CAST(GAME_DATE AS DATE)) as GAME_YEAR
    FROM df_view;
""")

# 3. Crear Tabla de Hechos (Fact_GameStats)
# Aquí dejamos las llaves foráneas y las métricas para Machine Learning
conn.execute("""
    CREATE TABLE IF NOT EXISTS Fact_GameStats AS
    SELECT 
        GAME_ID,
        TEAM_ID,
        GAME_DATE,
        IS_HOME,
        FGM, FGA, FG_PCT, 
        FG3M, FG3A, FG3_PCT, 
        FTM, FTA, FT_PCT, 
        REB, AST, STL, BLK, TOV, PF, PTS, PLUS_MINUS,
        TARGET_WIN
    FROM df_view;
""")

print("¡Esquema Estrella creado exitosamente en nba_warehouse.duckdb!")

# Prueba OLAP rápida: Puntos promedio por equipo
resultado = conn.execute("""
    SELECT t.TEAM_ABBREVIATION, AVG(f.PTS) as AVG_PTS
    FROM Fact_GameStats f
    JOIN Dim_Team t ON f.TEAM_ID = t.TEAM_ID
    GROUP BY t.TEAM_ABBREVIATION
    ORDER BY AVG_PTS DESC
    LIMIT 5;
""").fetchdf()

print("\nTop 5 equipos más anotadores (Consulta OLAP desde DuckDB):")
print(resultado)

conn.close()
