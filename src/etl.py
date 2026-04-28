import pandas as pd 
import os

def load_data():
    nodes = pd.read_csv('data/nodes.csv')
    edges = pd.read_csv('data/edges.csv')
    return nodes, edges
def validate_missing_values(nodes, edges):
    errors = []

    if nodes.isnull().values.any():
        errors.append("Nodes file contains missing values")

    if edges.isnull().values.any():
        errors.append("Edges file contains missing values")

    return errors
def validate_edge_references(nodes, edges):
    errors = []

    node_ids = set(nodes["id"])

    for _, edge in edges.iterrows():
        if edge["source"] not in node_ids:
            errors.append(f"Edge {edge['id']} has unknown source node: {edge['source']}")

        if edge["target"] not in node_ids:
            errors.append(f"Edge {edge['id']} has unknown target node: {edge['target']}")

    return errors
def validate_self_loops(edges):
    errors = []

    for _, edge in edges.iterrows():
        if edge["source"] == edge["target"]:
            errors.append(f"Edge {edge['id']} is a self-loop: {edge['source']} -> {edge['target']}")

    return errors
def validate_duplicate_edges(edges):
    errors = []
    seen = set()

    for _, edge in edges.iterrows():
        pair = (edge["source"], edge["target"])

        if pair in seen:
            errors.append(
                f"Edge {edge['id']} duplicates connection {edge['source']} -> {edge['target']}"
            )
        else:
            seen.add(pair)

    return errors
def validate_edge_lengths(edges):
    errors = []

    for _, edge in edges.iterrows():
        if edge["length"] <= 0:
            errors.append(
                f"Edge {edge['id']} has invalid length: {edge['length']}"
            )

        if edge["length"] > 10000:
            errors.append(
                f"Edge {edge['id']} has absurdly large length: {edge['length']}"
            )

    return errors
def validate_isolated_nodes(nodes, edges):
    errors = []

    connected_nodes = set(edges["source"]) | set(edges["target"])

    for _, node in nodes.iterrows():
        if node["id"] not in connected_nodes:
            errors.append(
                f"Node {node['id']} is isolated"
            )

    return errors
def save_validation_report(errors):
    os.makedirs("output", exist_ok=True)

    report = pd.DataFrame({
        "type": ["ERROR"] * len(errors),
        "message": errors
    })

    report.to_csv("output/validation_report.csv", index=False)
def clean_edges(nodes, edges):
    node_ids = set(nodes["id"])
    clean_rows = []
    seen = set()

    for _, edge in edges.iterrows():
        source = edge["source"]
        target = edge["target"]
        length = edge["length"]

        # pomijamy krawędzie z nieistniejącymi węzłami
        if source not in node_ids or target not in node_ids:
            continue

        # pomijamy self-loop
        if source == target:
            continue

        # pomijamy błędną długość
        if length <= 0 or length > 10000:
            continue

        # pomijamy duplikaty
        pair = (source, target)
        if pair in seen:
            continue

        seen.add(pair)
        clean_rows.append(edge)

    return pd.DataFrame(clean_rows)
def clean_nodes(nodes, clean_edges_df):
    used_node_ids = set(clean_edges_df["source"]) | set(clean_edges_df["target"])

    clean_nodes_df = nodes[nodes["id"].isin(used_node_ids)]

    return clean_nodes_df
def main():
    nodes, edges = load_data()
    errors = []
    errors.extend(validate_missing_values(nodes, edges))
    errors.extend(validate_edge_references(nodes, edges))
    errors.extend(validate_self_loops(edges))
    errors.extend(validate_duplicate_edges(edges))
    errors.extend(validate_edge_lengths(edges))
    errors.extend(validate_isolated_nodes(nodes, edges))
    save_validation_report(errors)
    clean_edges_df = clean_edges(nodes, edges)
    clean_edges_df.to_csv("output/clean_edges.csv", index=False)
    clean_nodes_df = clean_nodes(nodes, clean_edges_df)
    clean_nodes_df.to_csv("output/clean_nodes.csv", index=False)
    print("\nVALIDATION ERRORS:")
    for error in errors:
        print("-", error)
    print("NODES:")
    print(nodes)

    print("\nEDGES:")
    print(edges)


if __name__ == "__main__":
    main()