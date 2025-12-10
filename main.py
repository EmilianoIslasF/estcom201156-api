from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
import pymysql

# -----------------------------
# CONFIGURACIÓN NUEVA RDS
# -----------------------------

HOST = "database-1.c1akaeec0nf7.us-east-2.rds.amazonaws.com"
USER = "admin"
PASSWORD = "Emiliano123"
DB = "estcom_db"


# -----------------------------
# CONEXIÓN A RDS
# -----------------------------

def get_connection():
    return pymysql.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        database=DB,
        autocommit=True
    )

# -----------------------------
# CARGA DEL MODELO
# -----------------------------

model = joblib.load("./model.joblib")
columns = joblib.load("./model_columns.pkl")

# -----------------------------
# FASTAPI
# -----------------------------

app = FastAPI()

class InputData(BaseModel):
    cylinders: float
    displacement: float
    horsepower: float
    weight: float
    acceleration: float
    model_year: int
    origin: int

# -----------------------------
# INSERTAR LOG
# -----------------------------

def insert_log(values, prediction):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    INSERT INTO logs (
        cylinders,
        displacement,
        horsepower,
        weight,
        acceleration,
        model_year,
        origin,
        prediction
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """

    # values es una lista con 7 cosas, aquí las “desempacamos”
    cur.execute(query, (*values, prediction))

    conn.commit()
    cur.close()
    conn.close()

# -----------------------------
# ENDPOINTS
# -----------------------------

@app.get("/")
def root():
    return {"mensaje": "API funcionando correctamente."}

@app.post("/predict")
def predict(data: InputData):

    input_dict = data.dict()

    import pandas as pd
    df = pd.DataFrame([input_dict])

    # Crear columnas dummy como en entrenamiento
    df["origin_2"] = 1 if input_dict["origin"] == 2 else 0
    df["origin_3"] = 1 if input_dict["origin"] == 3 else 0

    # Quitar columna original
    df = df.drop(columns=["origin"])

    # Asegurar todas las columnas del modelo
    for col in columns:
        if col not in df.columns:
            df[col] = 0

    # Reordenar columnas
    df = df[columns]

    # Hacer predicción
    pred = float(model.predict(df)[0])

    # Guardar en RDS
    insert_log(
        [
            input_dict["cylinders"],
            input_dict["displacement"],
            input_dict["horsepower"],
            input_dict["weight"],
            input_dict["acceleration"],
            input_dict["model_year"],
            input_dict["origin"]
        ],
        pred
    )

    return {"mpg_predicho": pred}

@app.get("/stats")
def stats():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*), AVG(prediction) FROM logs;")
    total, avg_pred = cur.fetchone()

    cur.close()
    conn.close()

    return {"registros": total, "promedio_pred": avg_pred}

