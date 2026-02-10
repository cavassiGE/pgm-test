# visualize.py

import os
from datetime import datetime
from pyvis.network import Network
import networkx as nx

NET_OPTIONS = """
{
  "layout": {
    "hierarchical": {
      "enabled": true,
      "direction": "UD",
      "nodeSpacing": 120,
      "levelSeparation": 150,
      "treeSpacing": 200
    }
  },
  "physics": { "enabled": false }
}
"""

def visualize_tree(graph, root=1):
    net = Network(
        height="90vh",
        width="100%",
        bgcolor="#000000",
        font_color="white",
        directed=False,
    )

    net.set_options(NET_OPTIONS)

    levels = nx.single_source_shortest_path_length(graph, root)

    # ---- nodes ----
    for node in graph.nodes:
        net.add_node(
            node,
            label=str(node),
            level=levels.get(node, 0),
            shape="dot",
            size=10,
        )

    # ---- edges ----
    for u, v in graph.edges:
        net.add_edge(u, v)


    now = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    os.makedirs("output", exist_ok=True)

    filename = f"{now}_graph.html"
    net.write_html(os.path.join("output", filename), open_browser=False)
