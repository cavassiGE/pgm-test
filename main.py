# main.py

from build_pgm import graph_to_pgm

from inputs.base_input import get_base_input_data
from inputs.base_input_line import get_line_input_data
from inputs.generate_dataset import generate_dataset

from visualize import visualize_tree
from analyze_result import analyze_result

# graph, SLACK_NODE, voltage_df, pq_df = get_base_input_data()
# graph, SLACK_NODE, voltage_df, pq_df = get_line_input_data()
# graph, SLACK_NODE, voltage_df, pq_df = generate_dataset(10)
# graph, SLACK_NODE, voltage_df, pq_df = generate_dataset(50)
graph, SLACK_NODE, voltage_df, pq_df = generate_dataset(200)

result = graph_to_pgm(graph, SLACK_NODE, voltage_df, pq_df)

# visualize_tree(graph)

analyze_result(result)
