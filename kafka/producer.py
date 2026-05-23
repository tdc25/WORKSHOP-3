import json
import time
import pandas as pd

from kafka import KafkaProducer

# LOAD STREAMING DATA

df = pd.read_csv(
    "data/processed/unified_happiness.csv"
)

# CREATE KAFKA PRODUCER

producer = KafkaProducer(

    bootstrap_servers='localhost:9092',

    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# STREAM EVENTS

for _, row in df.iterrows():

    event = {

        "country": row["country"],
        "year": int(row["year"]),
        "gdp": float(row["gdp"]),
        "family": float(row["family"]),
        "health": float(row["health"]),
        "freedom": float(row["freedom"]),
        "generosity": float(row["generosity"]),
        "corruption": float(row["corruption"]),
        "actual_happiness_score": float(
            row["happiness_score"]
        )
    }

    producer.send(
        "happiness-predictions",
        value=event
    )

    print(f"Event sent: {event}")

    time.sleep(1)

# CLOSE PRODUCER

producer.flush()

producer.close()

print("\nStreaming completed")