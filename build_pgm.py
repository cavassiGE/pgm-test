# build_pgm.py

import math
import numpy as np
import pandas as pd
import networkx as nx

import config as conf

from power_grid_model.validation import assert_valid_input_data, validate_input_data
from power_grid_model import (DatasetType,
                              LoadGenType,
                              ComponentType,
                              PowerGridModel,
                              CalculationType,
                              CalculationMethod,
                              MeasuredTerminalType,
                              initialize_array,)


def voltage_sigma(voltage_df):
    nominal_voltage = voltage_df["voltage"].median()
    sigma = nominal_voltage * 0.01
    print("voltaga sigma", sigma)
    return float(sigma)


def graph_to_pgm(graph: nx.Graph,
                 slack_node: int,
                 voltage_df: pd.DataFrame,
                 pq_df: pd.DataFrame
                 ) -> PowerGridModel:

    input_data = {}


    # ---------------- NODES ----------------
    node_ids = [] 
    u_rated = []

    for node_id, data in graph.nodes(data=True):
        subtype = data.get("subtype")

        node_ids.append(node_id)
        u_rated.append(conf.SUBTYPE_VOLTAGE[subtype]) # always subtype 2 which is 400V

    nodes = initialize_array(DatasetType.input, ComponentType.node, len(node_ids))

    nodes["id"] = np.array(node_ids, dtype=np.int32)

    nodes["u_rated"] = np.full(len(node_ids), conf.LV_LN_VOLTAGE, dtype=np.float64) # TODO: may cause issues?


    # ---------------- LINES ----------------
    line_ids = []
    from_nodes = []
    to_nodes = []
    r1 = []
    x1 = []
    c1 = []

    line_id = conf.LINE_ID_START

    for node_a, node_b, edge_data in graph.edges(data=True):

        resistance  = edge_data.get("r_ohm", conf.DEFAULT_LINE_R_OHM)
        inductance  = edge_data.get("l_h", conf.DEFAULT_LINE_L_H)
        capacitance = edge_data.get("c_f", conf.DEFAULT_LINE_C_F)

        if None in (resistance, inductance, capacitance):
            print("None in resistance, inductance, or capacitance")
            continue

        reactance = 2.0 * math.pi * conf.FREQUENCY_HZ  * inductance

        line_ids.append(line_id)
        from_nodes.append(node_a)
        to_nodes.append(node_b)
        r1.append(resistance)
        x1.append(reactance)
        c1.append(capacitance)

        line_id += 1

    len_lines = len(line_ids)
    lines = initialize_array(DatasetType.input, ComponentType.line, len_lines)

    lines["id"] = np.array(line_ids, dtype=np.int32)

    lines["from_node"] = np.array(from_nodes, dtype=np.int32)
    lines["to_node"] = np.array(to_nodes, dtype=np.int32)
    lines["from_status"] = np.ones(len_lines, dtype=np.int8)
    lines["to_status"]   = np.ones(len_lines, dtype=np.int8)
    
    lines["r1"] = np.array(r1, dtype=np.float64)
    lines["x1"] = np.array(x1, dtype=np.float64)

    lines["c1"] = np.array(c1, dtype=np.float64)

    lines["tan1"]        = np.zeros(len_lines, dtype=np.float64)

    # TODO: needed? if so which one?
    # lines["i_n"] = np.full(len_lines, 200.0)
    # lines["i_n"] = np.zeros(len_lies, dtype=np.float64)


    # ---------------- SOURCE ----------------
    source = initialize_array(DatasetType.input, ComponentType.source, 1)

    source["id"][0] = conf.SLACK_SOURCE_ID
    source["node"][0] = np.int32(slack_node)
    source["status"][0] = 1

    source["u_ref"][0] = conf.SLACK_U_REF_PU
    source["u_ref_angle"][0] = conf.SLACK_U_REF_ANGLE_RAD

    source["sk"][0] = conf.SLACK_SK_VA
    source["rx_ratio"][0] = conf.SLACK_RX_RATIO
    source["z01_ratio"][0] = conf.SLACK_Z01_RATIO


    # ---------------- VOLTAGE SENSORS ----------------
    voltage_len = len(voltage_df)
    sym_voltage_sensor = initialize_array(DatasetType.input, ComponentType.sym_voltage_sensor, voltage_len)

    sensor_id = conf.VOLTAGE_SENSOR_ID_START
    VOLTAGE_SIGMA = voltage_sigma(voltage_df)

    # structure of voltage_df: df with columns [oid, time, voltage]
    for i, (_, row) in enumerate(voltage_df.iterrows()):
        oid = row["oid"]

        sym_voltage_sensor["id"][i] = sensor_id
        sym_voltage_sensor["measured_object"][i] = int(oid)
        sym_voltage_sensor["u_sigma"][i] = VOLTAGE_SIGMA

        # TODO: which one? the row["voltage"] value is around 230-240 V
        sym_voltage_sensor["u_measured"][i] = float(row["voltage"])
        # sym_voltage_sensor["u_measured"][i] = float(row["voltage"]) / conf.LV_LN_VOLTAGE

        # sym_voltage_sensor["u_angle_measured"][i] = 0.0 # TODO: needed? if so, reasonable value?

        sensor_id += 1


    # ---------------- SYM LOADS ----------------
    load_len = len(pq_df)
    sym_load = initialize_array(DatasetType.input, ComponentType.sym_load, load_len)

    load_id = conf.LOAD_ID_START
    oid_to_load_id = {}

    for i, (_, row) in enumerate(pq_df.iterrows()):
        node_id = int(row["oid"])

        sym_load["id"][i] = load_id
        sym_load["node"][i] = node_id
        sym_load["status"][i] = 1
        sym_load["type"][i] = LoadGenType.const_power

        oid_to_load_id[node_id] = load_id

        load_id += 1


    # ---------------- POWER SENSORS ----------------
    pq_len = len(pq_df)
    sym_power_sensor = initialize_array(DatasetType.input, ComponentType.sym_power_sensor, pq_len)

    sensor_id = conf.POWER_SENSOR_ID_START

    # structure of pq_df: df with columns: [oid, time, P_TOTAL, Q_TOTAL].
    for i, (_, row) in enumerate(pq_df.iterrows()):
        node_oid = int(row["oid"])

        sym_power_sensor["id"][i] = sensor_id

        sym_power_sensor["measured_object"][i] = int(oid_to_load_id[node_oid])
        sym_power_sensor["measured_terminal_type"][i] = MeasuredTerminalType.load

        # P and Q are in kW and kVAr
        P = float(row["P_TOTAL"]) * 1000.0
        Q = float(row["Q_TOTAL"]) * 1000.0

        sym_power_sensor["p_measured"][i] = P
        sym_power_sensor["q_measured"][i] = Q

        # TODO: maybe calculate a more accurate value?
        sym_power_sensor["p_sigma"][i] = 0.02 * abs(P) + 10.0
        sym_power_sensor["q_sigma"][i] = 0.03 * abs(Q) + 10.0

        sensor_id += 1

    # -------- Build & validate --------
    input_data[ComponentType.node] = nodes
    input_data[ComponentType.line] = lines
    input_data[ComponentType.source] = source
    input_data[ComponentType.sym_voltage_sensor] = sym_voltage_sensor
    input_data[ComponentType.sym_power_sensor] = sym_power_sensor
    input_data[ComponentType.sym_load] = sym_load

    assert_valid_input_data(
        input_data,
        calculation_type=CalculationType.state_estimation,
        symmetric=True,
    )

    validate_input_data(
        input_data, 
        calculation_type=CalculationType.state_estimation, 
        symmetric=True
    )

    model = PowerGridModel(input_data)

    result = model.calculate_state_estimation(
        symmetric=True,
        error_tolerance=conf.ERROR_TOLERANCE,
        max_iterations=conf.MAX_ITERATIONS,
        calculation_method=CalculationMethod.iterative_linear,
    )

    return result
