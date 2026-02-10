# inputs/generate_dataset.py

import random
import pandas as pd
import networkx as nx
import config as conf

VOLTAGE_LEVELS = [
    236.0,
    236.33,
    236.67,
    237.0,
    238.0,
]


def generate_dataset(total_nodes, seed=1337):
    random.seed(seed)

    graph = nx.Graph()

    slack_node = 1
    graph.add_node(slack_node, subtype=2)

    next_node_id = 2
    expandable = [slack_node]

    # ---------- create random tree ----------
    while next_node_id <= total_nodes and expandable:
        parent = expandable.pop(0)

        n_children = random.choice([1, 1, 2, 3, 5])

        for _ in range(n_children):
            if next_node_id > total_nodes:
                break

            child = next_node_id
            next_node_id += 1

            graph.add_node(child, subtype=2)
            graph.add_edge(
                parent,
                child,
                r_ohm=conf.DEFAULT_LINE_R_OHM,
                l_h=conf.DEFAULT_LINE_L_H,
                c_f=conf.DEFAULT_LINE_C_F,
            )

            expandable.append(child)

    # ---------- leaf nodes ----------
    leaf_nodes = [
        n for n in graph.nodes
        if graph.degree(n) == 1 and n != slack_node
    ]

    # ---------- voltage ----------
    voltage_df = pd.DataFrame(
        {
            "oid": leaf_nodes,
            "voltage": [round(random.choice(VOLTAGE_LEVELS), 3) for _ in leaf_nodes],
        }
    )

    # ---------- P/Q ----------
    pq_df = pd.DataFrame(
        {
            "oid": leaf_nodes,
            "P_TOTAL": [
                0.0 if random.random() < 0.15

                else
                round(random.uniform(-0.175, 0.175), 3) for _ in leaf_nodes
            ],

            "Q_TOTAL": [
                0.0 if random.random() < 0.15

                else
                round(random.uniform(-0.175, 0.175), 3) for _ in leaf_nodes],
        }
    )

    return graph, slack_node, voltage_df, pq_df
