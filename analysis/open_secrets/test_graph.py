import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

def create_tripartite_projection(edges_AB, edges_BC, node_types={'A': [], 'B': [], 'C': []}, 
                               weight_type='occurrence'):
    """
    Create projections of a tripartite network A-B-C onto each node type.
    
    Parameters:
    -----------
    edges_AB : list of tuples
        Edges between type A and B nodes: [(a1, b1), (a2, b2), ...]
    edges_BC : list of tuples
        Edges between type B and C nodes: [(b1, c1), (b2, c2), ...]
    node_types : dict
        Dictionary containing lists of nodes for each type
    weight_type : str
        'occurrence' for number of shared connections
        'jaccard' for Jaccard similarity
    
    Returns:
    --------
    dict : Dictionary containing the three projected graphs
    """
    # Create the full tripartite graph
    G = nx.Graph()
    
    # Add nodes with their types
    for node_type, nodes in node_types.items():
        for node in nodes:
            G.add_node(node, type=node_type)
    
    # Add edges
    G.add_edges_from(edges_AB)
    G.add_edges_from(edges_BC)
    
    def project_graph(G, source_type, through_type):
        projection = nx.Graph()
        source_nodes = [n for n, attr in G.nodes(data=True) 
                       if attr.get('type') == source_type]
        
        for n1 in source_nodes:
            for n2 in source_nodes:
                if n1 < n2:  # Avoid duplicate edges
                    # Find shared neighbors
                    n1_neighbors = set(n for n in G.neighbors(n1) 
                                    if G.nodes[n]['type'] == through_type)
                    n2_neighbors = set(n for n in G.neighbors(n2) 
                                    if G.nodes[n]['type'] == through_type)
                    
                    shared = n1_neighbors & n2_neighbors
                    
                    if len(shared) > 0:
                        if weight_type == 'occurrence':
                            weight = len(shared)
                        else:  # jaccard
                            weight = len(shared) / len(n1_neighbors | n2_neighbors)
                        
                        projection.add_edge(n1, n2, weight=weight)
        
        return projection
    
    # Create all possible projections
    projections = {
        'A': project_graph(G, 'A', 'B'),
        'B': nx.Graph(),  # B can be projected through either A or C
        'C': project_graph(G, 'C', 'B')
    }
    
    # Special handling for type B projection (can go through either A or C)
    B_through_A = project_graph(G, 'B', 'A')
    B_through_C = project_graph(G, 'B', 'C')
    
    # Combine B projections
    projections['B'] = nx.compose(B_through_A, B_through_C)
    
    return projections

def visualize_projection(G, title="Network Projection"):
    """
    Visualize a projected network with edge weights shown by thickness.
    
    Parameters:
    -----------
    G : networkx.Graph
        Projected graph to visualize
    title : str
        Title for the plot
    """
    plt.figure(figsize=(10, 8))
    pos = nx.spring_layout(G)
    
    # Draw edges with varying thickness based on weight
    weights = [G[u][v]['weight'] for u, v in G.edges()]
    nx.draw_networkx_edges(G, pos, width=weights, alpha=0.5)
    
    # Draw nodes
    nx.draw_networkx_nodes(G, pos, node_size=500)
    
    # Add labels
    nx.draw_networkx_labels(G, pos)
    
    plt.title(title)
    plt.axis('off')
    plt.tight_layout()
    plt.show()

# Example usage
if __name__ == "__main__":
    # Example data
    node_types = {
        'A': ['a1', 'a2', 'a3'],
        'B': ['b1', 'b2', 'b3', 'b4'],
        'C': ['c1', 'c2', 'c3']
    }
    
    edges_AB = [('a1', 'b1'), ('a1', 'b2'), ('a2', 'b2'), 
                ('a2', 'b3'), ('a3', 'b3'), ('a3', 'b4')]
    edges_BC = [('b1', 'c1'), ('b2', 'c1'), ('b2', 'c2'), 
                ('b3', 'c2'), ('b3', 'c3'), ('b4', 'c3')]
    
    # Create projections
    projections = create_tripartite_projection(edges_AB, edges_BC, node_types)
    
    # Visualize each projection
    for node_type, graph in projections.items():
        visualize_projection(graph, f"Projection onto type {node_type} nodes")