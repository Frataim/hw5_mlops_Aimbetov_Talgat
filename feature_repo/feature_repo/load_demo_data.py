import json
import datetime
import psycopg
from feast.driver_test_data import create_driver_hourly_stats_df


def convert_numpy_types(value):
    if hasattr(value, "item"):
        return value.item()
    return value


def insert_rows():
    now = datetime.datetime.now().replace(microsecond=0, second=0, minute=0)
    start_date = now - datetime.timedelta(days=1)
    end_date = now + datetime.timedelta(days=15)

    driver_entities = [1001, 1002, 1003, 1004, 1005]
    driver_df = create_driver_hourly_stats_df(driver_entities, start_date, end_date)

    conninfo = "postgresql://tuser:12345@localhost:5433/mydb?sslmode=disable"

    with psycopg.connect(conninfo=conninfo) as conn:
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS feast_driver_hourly_stats")
        conn.commit()

        cur.execute("""
            CREATE TABLE feast_driver_hourly_stats (
                idx SERIAL PRIMARY KEY,
                event_timestamp TIMESTAMP NOT NULL,
                driver_id INTEGER NOT NULL,
                conv_rate DOUBLE PRECISION,
                acc_rate DOUBLE PRECISION,
                avg_daily_trips INTEGER,
                created TIMESTAMP NOT NULL,
                driver_metadata JSONB,
                driver_config JSONB,
                driver_profile JSONB
            )
        """)
        conn.commit()

        insert_sql = """
            INSERT INTO feast_driver_hourly_stats
            (event_timestamp, driver_id, conv_rate, acc_rate, avg_daily_trips, created,
             driver_metadata, driver_config, driver_profile)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        rows = []
        for i in range(min(100, len(driver_df))):
            row = driver_df.iloc[i]
            rows.append((
                convert_numpy_types(row["event_timestamp"]),
                int(row["driver_id"]),
                float(row["conv_rate"]),
                float(row["acc_rate"]),
                int(row["avg_daily_trips"]),
                convert_numpy_types(row["created"]),
                json.dumps(row["driver_metadata"]) if isinstance(row["driver_metadata"], dict) else str(row["driver_metadata"]),
                json.dumps(row["driver_config"]) if isinstance(row["driver_config"], dict) else str(row["driver_config"]),
                json.dumps(row["driver_profile"]) if isinstance(row["driver_profile"], dict) else str(row["driver_profile"]),
            ))

        cur.executemany(insert_sql, rows)
        conn.commit()

        cur.execute("SELECT COUNT(*) FROM feast_driver_hourly_stats")
        count = cur.fetchone()[0]
        print(f"Inserted rows: {count}")


if __name__ == "__main__":
    insert_rows()
