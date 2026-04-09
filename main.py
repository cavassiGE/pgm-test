# main.py

import json
import pandas as pd
import networkx as nx

from build_pgm import graph_to_pgm
from visualize import visualize_graph
from analyze_result import analyze_result
from utils import print_df_info
    
SLACK_NODE = 1

with open("graph.json") as f:
    graph_data = json.load(f)

graph = nx.node_link_graph(graph_data)
voltage_df = pd.read_csv("voltage.csv")
pq_df = pd.read_csv("pq.csv")

result = graph_to_pgm(graph, SLACK_NODE, voltage_df, pq_df)

visualize_graph(graph, "graph", SLACK_NODE)

print_df_info(voltage_df, pq_df)
analyze_result(result)
