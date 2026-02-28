import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import ibis

    con = ibis.duckdb.connect("taxi_pipeline.duckdb")

    # list tables
    con.list_tables()
    return (con,)


@app.cell
def _(con):
    # create a stable view pointing to the dlt dataset schema
    con.raw_sql("""
    create or replace view nyc_taxi_data_v as
    select * from taxi_pipeline_data_20260228063850.nyc_taxi_data
    """)

    t = con.table("nyc_taxi_data_v")

    # Q1
    start_dt = t["trip_pickup_date_time"].min().execute()
    end_dt = t["trip_pickup_date_time"].max().execute()

    # Q2: inspect first
    payment_values = t["payment_type"].value_counts().execute()

    # choose ONE of these depending on what payment_values shows:
    # credit_share = ((t["payment_type"] == 1).cast("int").sum() / t.count()).execute()
    credit_share = ((t["payment_type"].lower().like("%credit%")).cast("int").sum() / t.count()).execute()

    # Q3
    total_tips = t["tip_amt"].sum().execute()

    start_dt, end_dt, payment_values, credit_share, total_tips
    return


if __name__ == "__main__":
    app.run()
