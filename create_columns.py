import joblib

columns = ["cylinders", "displacement", "horsepower", "weight", "acceleration"]

joblib.dump(columns, "model_columns.pkl")

print("Archivo model_columns.pkl creado correctamente.")
