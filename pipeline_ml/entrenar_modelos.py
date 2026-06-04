import duckdb
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import Ridge
from sklearn.metrics import accuracy_score, mean_squared_error, classification_report
import joblib

print("1. Extrayendo datos del Data Warehouse (DuckDB)...")
conn = duckdb.connect('./nba_warehouse.duckdb')

# Extraemos las métricas de la tabla de hechos. 
# NOTA: Omitimos puntos (PTS) y variables que causarían "fuga de datos" (data leakage) 
# si queremos predecir el resultado antes de que termine el juego. 
# Usaremos estadísticas de eficiencia y tiros.
df = conn.execute("""
    SELECT 
        IS_HOME, FG_PCT, FG3_PCT, FT_PCT, REB, AST, STL, BLK, TOV, PF, 
        TARGET_WIN, PLUS_MINUS
    FROM Fact_GameStats
""").fetchdf()
conn.close()

# 2. Definir Features (X) y Targets (y)
X = df.drop(columns=['TARGET_WIN', 'PLUS_MINUS'])
y_class = df['TARGET_WIN']      # Para Clasificación
y_reg = df['PLUS_MINUS']        # Para Regresión

# Dividir en entrenamiento (80%) y prueba (20%)
X_train, X_test, y_train_class, y_test_class = train_test_split(X, y_class, test_size=0.2, random_state=42)
_, _, y_train_reg, y_test_reg = train_test_split(X, y_reg, test_size=0.2, random_state=42)

print("\n2. Escalando los datos...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Guardar el scaler para usarlo después en la API
joblib.dump(scaler, 'Api/scaler_nba.joblib')

print("\n3. Entrenando Modelo de Clasificación (Random Forest)...")
# Usamos Random Forest porque es robusto y excelente para este tipo de tabular
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train_scaled, y_train_class)
y_pred_class = clf.predict(X_test_scaled)

print(f"Precisión (Accuracy): {accuracy_score(y_test_class, y_pred_class):.2f}")
print("Reporte de Clasificación:")
print(classification_report(y_test_class, y_pred_class))

# Guardar modelo de clasificación
joblib.dump(clf, 'Api/modelo_clasificacion.joblib')

print("\n4. Entrenando Modelo de Regresión (Ridge Regression)...")
# Usamos Ridge (Regresión Lineal con regularización) para predecir el margen de puntos
reg = Ridge(alpha=1.0)
reg.fit(X_train_scaled, y_train_reg)
y_pred_reg = reg.predict(X_test_scaled)

mse = mean_squared_error(y_test_reg, y_pred_reg)
print(f"Error Cuadrático Medio (MSE): {mse:.2f}")

# Guardar modelo de regresión
joblib.dump(reg, 'Api/modelo_regresion.joblib')

print("\n¡Pipeline de Machine Learning completado!")
print("Archivos generados listos para la API: 'scaler_nba.joblib', 'modelo_clasificacion.joblib', 'modelo_regresion.joblib'")