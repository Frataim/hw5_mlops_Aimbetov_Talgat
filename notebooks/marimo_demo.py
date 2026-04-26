import marimo

__generated_with = "0.23.3"
app = marimo.App()


@app.cell
def _():
    import pandas as pd
    import sqlite3

    return pd, sqlite3


@app.cell
def _(pd):
    df = pd.DataFrame(
        {
            "feature_1": [1.0, 2.0, 3.0],
            "feature_2": [10, 20, 30],
            "target": [0, 1, 1],
        }
    )
    df
    return (df,)


@app.cell
def _(df, pd, sqlite3):
    conn = sqlite3.connect(":memory:")
    df.to_sql("features", conn, index=False, if_exists="replace")
    query = "SELECT * FROM features WHERE target = 1"
    result = pd.read_sql_query(query, conn)
    result
    return


if __name__ == "__main__":
    app.run()
