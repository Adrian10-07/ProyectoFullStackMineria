import pandas as pd
from nba_api.stats.endpoints import leaguegamelog
import time

def fetch_nba_data(seasons):
    all_games = []
    
    print("Iniciando la extracción de datos de la NBA...")
    
    for season in seasons:
        print(f"Descargando temporada {season}...")
        try:
            # player_or_team_abbreviation='T' trae las métricas a nivel de equipo
            game_log = leaguegamelog.LeagueGameLog(
                season=season, 
                player_or_team_abbreviation='T'
            )
            # Extraer el DataFrame de la respuesta de la API
            df_season = game_log.get_data_frames()[0]
            all_games.append(df_season)
            
            # Pausa de 2 segundos para no saturar el endpoint
            time.sleep(2)
            
        except Exception as e:
            print(f"Error al descargar la temporada {season}: {e}")
            
    if all_games:
        # Unir todas las temporadas en un solo DataFrame
        df_final = pd.concat(all_games, ignore_index=True)
        
        # Guardar en disco
        filename = "datos/dataset_crudo_nba.csv"
        df_final.to_csv(filename, index=False)
        
        print(f"\n¡Éxito! Pipeline de extracción completado.")
        print(f"Dataset guardado como '{filename}' con {len(df_final)} registros y {len(df_final.columns)} columnas.")
        return df_final
    else:
        print("No se pudieron obtener los datos. Revisa tu conexión o los parámetros.")
        return None

if __name__ == "__main__":
    # Formato requerido por la API: YYYY-YY
    temporadas_a_extraer = ['2021-22', '2022-23', '2023-24']
    df = fetch_nba_data(temporadas_a_extraer)
    
    if df is not None:
        # Un vistazo rápido a los datos crudos
        print("\nPrimeras 5 filas del dataset:")
        print(df[['TEAM_ABBREVIATION', 'GAME_DATE', 'MATCHUP', 'WL', 'PTS']].head())