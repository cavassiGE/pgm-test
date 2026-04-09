# analyze_results.py

import pandas as pd
from power_grid_model import ComponentType


def analyze_result(result):
    print()
    print("Nodes")
    print(pd.DataFrame(result[ComponentType.node]).to_string())

    print("\nLines")
    print(pd.DataFrame(result[ComponentType.line]).to_string())

    print("\nSources")
    print(pd.DataFrame(result[ComponentType.source]).to_string())

    print("\nSym_voltage_sensors")
    print(pd.DataFrame(result[ComponentType.sym_voltage_sensor]).to_string())

    print("\nSym_power_sensors")
    print(pd.DataFrame(result[ComponentType.sym_power_sensor]).to_string())

    print("\nSym_loads")
    print(pd.DataFrame(result[ComponentType.sym_load]).to_string())
