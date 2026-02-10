# inputs/base_input_with_line.py

import pandas as pd
import networkx as nx

import config as conf


def get_line_input_data():
    graph = nx.Graph()

    graph.add_node(1, subtype=2)
    graph.add_node(2, subtype=2)

    graph.add_edge(
            1,
            2,
            r_ohm=conf.DEFAULT_LINE_R_OHM,
            l_h=conf.DEFAULT_LINE_L_H,
            c_f=conf.DEFAULT_LINE_C_F)

    slack_node = 1

    voltage_df = pd.DataFrame(
        {
            "oid": [2],
            "voltage": [240.0],
        }
    )

    pq_df = pd.DataFrame(
        {
            "oid": [2],
            "P_TOTAL": [1.0],
            "Q_TOTAL": [0.3],
        }
    )

    return graph, slack_node, voltage_df, pq_df