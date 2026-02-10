# inputs/base_input.py

import pandas as pd
import networkx as nx


def get_base_input_data():
    graph = nx.Graph()
    graph.add_node(1, subtype=2)
    slack_node = 1

    voltage_df = pd.DataFrame(
        {
            "oid": [1],
            "time": [0],
            "voltage": [230.0],
        }
    )


    pq_df = pd.DataFrame(
        {
            "oid": [1],
            "time": [0],
            "P_TOTAL": [1.0],
            "Q_TOTAL": [0.2],
        }
    )
    return graph, slack_node, voltage_df, pq_df
