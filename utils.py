# visualize.py

def print_df_info(voltage_df, pq_df):
    print("\n--- Voltage ---")
    print("Count:", len(voltage_df))
    print("Average:", voltage_df["voltage"].mean())
    print("Max:", voltage_df["voltage"].max())
    print("Min:", voltage_df["voltage"].min())
    print("all: ")
    print(voltage_df[["oid", "voltage"]])

    print("\n--- P (Active Power) ---")
    print("Count:", len(pq_df))
    print("Average:", pq_df["P_TOTAL"].mean())
    print("Max:", pq_df["P_TOTAL"].max())
    print("Min:", pq_df["P_TOTAL"].min())

    print("\n--- Q (Reactive Power) ---")
    print("Count:", len(pq_df))
    print("Average:", pq_df["Q_TOTAL"].mean())
    print("Max:", pq_df["Q_TOTAL"].max())
    print("Min:", pq_df["Q_TOTAL"].min())
    print("all: ")
    print(pq_df[["oid", "P_TOTAL", "Q_TOTAL"]])
    print()