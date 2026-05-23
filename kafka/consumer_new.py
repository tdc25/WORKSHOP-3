import json
import joblib
import pandas as pd
import psycopg
import time

from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable

# =========================================
# 1. CARGAR EL MODELO SÉRIALIZADO
# =========================================
try:
    model = joblib.load("models/model.pkl")
    print("✅ Modelo cargado exitosamente.")
except Exception as e:
    print(f"❌ Error al cargar el modelo: {e}")
    exit(1)


# =========================================
# 2. CONEXIÓN A POSTGRESQL
# =========================================
# Nota: Usamos host="postgres" porque el consumidor corre dentro de la red de Docker
try:
    conn = psycopg.connect(
        dbname="happiness_db",
        user="admin",
        password="admin",
        host="postgres",
        port=5432
    )
    cursor = conn.cursor()
    print("✅ Conectado a PostgreSQL exitosamente.")
except Exception as e:
    print(f"❌ Error de conexión a PostgreSQL: {e}")
    exit(1)


# =========================================
# 3. CONEXIÓN A KAFKA (CON REINTENTOS)
# =========================================
# Nota: Usamos el puerto interno 29092 para la comunicación dentro de Docker
while True:
    try:
        consumer = KafkaConsumer(
            "happiness-predictions",
            bootstrap_servers="kafka:29092",
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            group_id="happiness-group",
            value_deserializer=lambda x: json.loads(x.decode("utf-8"))
        )
        print("✅ Conectado a Apache Kafka exitosamente.")
        break
    except NoBrokersAvailable:
        print("⏳ Kafka no está listo aún... reintentando en 5 segundos.")
        time.sleep(5)

print("🚀 Consumidor escuchando eventos en tiempo real...")


# =========================================
# 4. REQUERIMIENTOS DE VALIDACIÓN
# =========================================
REQUIRED_FIELDS = [
    "country", "year", "gdp", "family", 
    "health", "freedom", "generosity", 
    "corruption", "actual_happiness_score"
]

def validate_event(event):
    """Valida que no falten campos y que tengan tipos de datos correctos."""
    # Verificar campos faltantes
    for field in REQUIRED_FIELDS:
        if field not in event or event[field] is None:
            return False
            
    # Validar tipos de datos numéricos básicos
    try:
        float(event["gdp"])
        float(event["family"])
        float(event["health"])
        float(event["freedom"])
        float(event["generosity"])
        float(event["corruption"])
        float(event["actual_happiness_score"])
        int(event["year"])
    except (ValueError, TypeError):
        return False

    return True


# =========================================
# 5. CICLO PRINCIPAL DE CONSUMO
# =========================================
for message in consumer:
    event = message.value
    print(f"\n📥 Evento recibido de Kafka: {event['country']} ({event.get('year')})")

    # --- VALIDACIÓN INICIAL ---
    if validate_event(event):
        status = "VALID"
    else:
        status = "INVALID_SCHEMA"


    # --- GUARDAR EN TABLA RAW (Requerimiento de Trazabilidad) ---
    try:
        cursor.execute("""
            INSERT INTO raw_happiness_events (
                country,
                year,
                gdp,
                family_score,
                health,
                freedom,
                generosity,
                corruption,
                actual_happiness_score,
                processing_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """, (
            event.get("country"),
            event.get("year"),
            event.get("gdp"),
            event.get("family"),
            event.get("health"),
            event.get("freedom"),
            event.get("generosity"),
            event.get("corruption"),
            event.get("actual_happiness_score"),
            status  # Guarda el estado exigido (VALID / INVALID_SCHEMA)
        ))
        
        # Recuperamos el ID generado para enlazarlo con la tabla de hechos (Fact Table)
        raw_event_id = cursor.fetchone()[0]
        conn.commit()
        print(f"💾 Evento RAW guardado en la BD con Estado: {status} (ID: {raw_event_id})")
        
    except Exception as db_err:
        conn.rollback()
        print(f"❌ Error al insertar en raw_happiness_events: {db_err}")
        continue  # Evita que el pipeline colapse si falla la base de datos


    # --- FILTRO DE CONTROL DE ERRORES ---
    if status != "VALID":
        print(f"⚠️ Evento ignorado para predicción debido a esquema inválido.")
        continue  # Salta al siguiente mensaje sin tumbar el contenedor


    # --- PREPARACIÓN DE FEATURES (Orden Exacto del Modelo) ---
    features = pd.DataFrame([{
        "gdp": float(event["gdp"]),
        "family": float(event["family"]),
        "health": float(event["health"]),
        "freedom": float(event["freedom"]),
        "generosity": float(event["generosity"]),
        "corruption": float(event["corruption"])
    }])


    # --- INFERENCIA EN TIEMPO REAL ---
    try:
        prediction = model.predict(features)[0]
        actual_score = float(event["actual_happiness_score"])
        error = abs(actual_score - prediction)
    except Exception as ml_err:
        print(f"❌ Error al generar la predicción: {ml_err}")
        # Opcional: Aquí podrías actualizar el estado del registro raw a 'PREDICTION_ERROR'
        continue


    # --- GUARDAR RESULTADOS EN LA FACT TABLE ---
    try:
        cursor.execute("""
            INSERT INTO fact_predictions (
                raw_event_id,
                country,
                year,
                predicted_score,
                actual_score,
                prediction_error,
                prediction_timestamp
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        """, (
            raw_event_id,  # Llave foránea que conecta al evento original
            event["country"],
            int(event["year"]),
            float(prediction),
            actual_score,
            float(error)
        ))
        conn.commit()
        print("📊 Predicción guardada exitosamente en fact_predictions.")
        
    except Exception as fact_err:
        conn.rollback()
        print(f"❌ Error al insertar en fact_predictions: {fact_err}")
        continue


    # --- LOGS DE CONTROL DE CALIDAD ---
    print("\n📈 Resultados del Pipeline:")
    print(f"   -> País: {event['country']}")
    print(f"   -> Puntaje Real: {actual_score:.4f}")
    print(f"   -> Puntaje Predicho: {prediction:.4f}")
    print(f"   -> Error de Predicción: {error:.4f}")
    print("-" * 50)