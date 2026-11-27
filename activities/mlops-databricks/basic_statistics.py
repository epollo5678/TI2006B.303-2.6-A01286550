# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # Estadística básica de transacciones
# MAGIC
# MAGIC **Autor:** Denzel Cervantes (A01286550)
# MAGIC
# MAGIC **Pregunta:** ¿Cómo varían los montos de las transacciones entre canales?
# MAGIC
# MAGIC **Fuente de datos:** datos sintéticos del ejemplo de la actividad (200 transacciones generadas con numpy, semilla 42). No es un dataset real.
# MAGIC
# MAGIC **Columnas:**
# MAGIC - `channel`: canal de la transacción (Online o Store), 100 de cada uno.
# MAGIC - `amount`: monto de la transacción, en unidades sintéticas (no es una moneda real).
# MAGIC
# MAGIC **Valores faltantes:** quito las filas que no tengan `amount` o `channel`. No las relleno con cero ni con el promedio, porque eso cambiaría las estadísticas.

# COMMAND ----------

# MAGIC %pip install -q plotly

# COMMAND ----------

import numpy as np
import pandas as pd
import plotly
import plotly.express as px

rng = np.random.default_rng(42)
df = pd.DataFrame({
    "channel": ["Online"] * 100 + ["Store"] * 100,
    "amount": np.round(rng.lognormal(3.5, 0.6, 200), 2),
})
df.loc[0, "amount"] = np.nan

print("Versions:", np.__version__, pd.__version__, plotly.__version__)
print("Rows:", len(df))
print("Missing values:", df[["amount", "channel"]].isna().sum())

# COMMAND ----------

clean = df.dropna(subset=["amount", "channel"]).copy()
if len(clean) < 2 or not np.isfinite(clean["amount"]).all():
    raise ValueError("Need at least two finite amounts")

print("Filas analizadas:", len(clean))
print(clean["amount"].describe().round(2))
print("Median:", round(clean["amount"].median(), 2))

# COMMAND ----------

by_channel = clean.groupby("channel")["amount"].agg(["count", "mean", "median", "std"]).round(2)
print(by_channel)

# revisar que los conteos cuadren
assert len(df) == 200
assert by_channel["count"].sum() == len(clean) == 199
print("Los conteos por canal suman", by_channel["count"].sum())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gráficas

# COMMAND ----------

histogram = px.histogram(
    clean, x="amount", nbins=20, title="Transaction amount distribution",
    labels={"amount": "Amount (synthetic units)"},
)
histogram.show()

# COMMAND ----------

box = px.box(
    clean, x="channel", y="amount", title="Amounts by channel",
    labels={"amount": "Amount (synthetic units)", "channel": "Channel"},
)
box.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Conclusiones
# MAGIC
# MAGIC - Había 200 filas y 1 no tenía monto, así que analicé 199. Esa fila era de Online, por eso Online quedó con 99 y Store con 100. Como es solo 1 de 200 casi no cambia los resultados.
# MAGIC - El promedio (37.61) es más alto que la mediana (32.06). Hay algunos montos muy altos que jalan el promedio hacia arriba, el máximo es 190.25. La desviación estándar es 23.12.
# MAGIC - En el histograma se ve que la mayoría de los montos están entre 20 y 45 aprox. (Q1 = 22.31, Q3 = 45.72) y hay una cola larga hacia la derecha. Casi el 80% de los montos son menores a 50.
# MAGIC - En el box plot las medianas de los dos canales son muy parecidas (Online 32.78, Store 30.64). Store tiene el promedio más alto (39.55 vs 35.65) y mucha más variación (std 27.84 vs 17.01) por unos cuantos montos muy altos, que se ven como puntos arriba de la caja.
# MAGIC - Los datos son sintéticos y los dos canales salen de la misma distribución, entonces estas diferencias son por azar y no porque un canal sea realmente distinto.
# MAGIC
# MAGIC **Limitación:** son pocos datos (unos 100 por canal) y son inventados. Con otra semilla los números cambiarían, así que no sirve para sacar conclusiones de un negocio real.