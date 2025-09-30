import neat
import networkx as nx
import matplotlib.pyplot as plt

def draw_net(config, genome, filename=None):
    import networkx as nx
    import matplotlib.pyplot as plt

    G = nx.DiGraph()

    num_inputs = config.genome_config.num_inputs
    num_outputs = config.genome_config.num_outputs
    output_start = num_inputs

    for node_id in genome.nodes:
        if node_id < num_inputs and node_id >= 0:
            node_type = 'input'
        elif node_id < 0:
            node_type = 'input'  # bias node treated as input
        elif node_id >= output_start and node_id < output_start + num_outputs:
            node_type = 'output'
        else:
            node_type = 'hidden'
        G.add_node(node_id, type=node_type)

    for (src, dst), conn_gene in genome.connections.items():
        if conn_gene.enabled:
            G.add_edge(src, dst, weight=round(conn_gene.weight, 3))

    pos = {}

    # Include bias (negative node ids) with inputs
    input_ids = [nid for nid, data in G.nodes(data=True) if data.get('type') == 'input' or nid < 0]
    hidden_ids = [nid for nid, data in G.nodes(data=True) if data.get('type') == 'hidden']
    output_ids = [nid for nid, data in G.nodes(data=True) if data.get('type') == 'output']

    for i, node_id in enumerate(sorted(input_ids)):
        pos[node_id] = (0, -i)
    for i, node_id in enumerate(sorted(hidden_ids)):
        pos[node_id] = (1, -i)
    for i, node_id in enumerate(sorted(output_ids)):
        pos[node_id] = (2, -i)

    node_colors = []
    for _, data in G.nodes(data=True):
        t = data.get('type', 'hidden')
        if t == 'input':
            node_colors.append('lightgreen')
        elif t == 'output':
            node_colors.append('lightcoral')
        else:
            node_colors.append('lightblue')

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=800)
    nx.draw_networkx_labels(G, pos)
    nx.draw_networkx_edges(G, pos, arrowstyle='-|>', arrowsize=20)
    edge_labels = {(u, v): f"{d['weight']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.axis('off')
    plt.title("NEAT Genome Network Visualization")

    if filename:
        plt.savefig(filename)
        print(f"Saved network visualization to {filename}")
    else:
        plt.show()
