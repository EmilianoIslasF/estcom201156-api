import pandas as pd
import pyarrow.feather as feather
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

# 1. Cargar Feather
data = feather.read_feather("auto_mpg.feather")

# 1.5 Eliminar columna de nombres
if "car_name" in data.columns:
    data = data.drop(columns=["car_name"])

# 2. One Hot Encoding de origin
data = pd.get_dummies(data, columns=['origin'], drop_first=True)

# 3. Separar X y y
X = data.drop("mpg", axis=1)
y = data["mpg"]

# 4. Train Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 5. Entrenar modelo
model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# 6. Guardar modelo y columnas exactas
joblib.dump(model, "model.joblib")
joblib.dump(list(X_train.columns), "model_columns.pkl")

print("Modelo entrenado y guardado correctamente.")

