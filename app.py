import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import heapq

# ===== NODE DATA =====
node_names = {
    0: "Aashu's home", 1: "H1", 2: "H2", 3: "Turn 1", 4: "Shop 1",
    5: "H3", 6: "Med2", 7: "Med1", 8: "Turn 2", 9: "Mahadev Temple",
    10: "CSIT Gate", 11: "Gate 1", 12: "Med3", 13: "Graphic Era Deemed to be University",
    14: "Vegetable Market", 15: "Gate 2", 16: "Church", 17: "Med7",
    18: "Graphic Era Hill University", 19: "Air Force", 20: "4-way (right side)",
    21: "Mess 1", 22: "Mess 2", 23: "4-way (left side)", 24: "Med6",
    25: "Med5", 26: "Turn 4", 27: "Turn 3", 28: "Sam's home", 29: "H4",
    30: "Turn 6", 31: "HDFC ATM", 32: "Med4"
}

store_nodes = {
    7: "Med1", 6: "Med2", 12: "Med3", 32: "Med4",
    25: "Med5", 24: "Med6", 17: "Med7"
}

store_inventory = {
    "Med1": ["acetaminophen", "amoxicillin", "ibuprofen", "levothyroxine", "pantoprazole"],
    "Med2": ["losartan", "azithromycin", "cetirizine", "doxycycline", "ranitidine"],
    "Med3": ["omeprazole", "clopidogrel", "amlodipine", "salbutamol", "montelukast"],
    "Med4": ["metformin", "insulin", "acetaminophen", "diclofenac", "ranitidine"],
    "Med5": ["atorvastatin", "levothyroxine", "omeprazole", "hydroxychloroquine", "montelukast"],
    "Med6": ["ibuprofen", "cetirizine", "metformin", "lisinopril", "dexamethasone"],
    "Med7": ["azithromycin", "montelukast", "insulin", "pantoprazole", "amlodipine"]
}

medicine_to_generic = {
    "paracetamol": "acetaminophen",
    "crocin": "acetaminophen",
    "tylenol": "acetaminophen",
    "rantac": "ranitidine",
    "brufen": "ibuprofen",
    "zyrtec": "cetirizine",
    "augmentin": "amoxicillin",
    "synthroid": "levothyroxine",
    "pantocid": "pantoprazole",
    "zithromax": "azithromycin",
    "glucophage": "metformin",
    "plavix": "clopidogrel",
    "norvasc": "amlodipine",
    "ventolin": "salbutamol",
    "singulair": "montelukast",
    "lipitor": "atorvastatin",
    "plaquenil": "hydroxychloroquine",
    "prevacid": "omeprazole",
    "voltaren": "diclofenac",
    "prinivil": "lisinopril",
    "dexona": "dexamethasone"
}

# ===== GRAPH =====
def build_graph():
    G = nx.Graph()
    edges = [
        (0,1,1),(0,3,1),(0,27,1),(1,2,1),(3,4,1),(3,7,2),
        (4,5,1),(5,6,1),(7,8,1),(8,9,2),(8,10,1),(10,11,2),
        (11,12,1),(12,13,1),(13,14,2),(14,15,1),(14,19,3),
        (15,16,1),(16,17,1),(17,18,2),(20,21,1),(20,16,1),
        (20,23,1),(21,22,1),(21,26,2),(22,23,1),(23,24,1),
        (24,25,1),(25,31,2),(26,27,1),(27,28,1),(28,29,1),
        (28,30,2),(30,31,1),(31,32,1)
    ]
    G.add_weighted_edges_from(edges)
    return G

# ===== DIJKSTRA =====
def dijkstra(graph, start):
    distances = {node: float('inf') for node in graph.nodes}
    previous = {node: None for node in graph.nodes}
    distances[start] = 0

    queue = [(0, start)]

    while queue:
        current_distance, current_node = heapq.heappop(queue)

        for neighbor in graph.neighbors(current_node):
            weight = graph[current_node][neighbor]['weight']
            distance = current_distance + weight

            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous[neighbor] = current_node
                heapq.heappush(queue, (distance, neighbor))

    return distances, previous

def reconstruct_path(previous, start, end):
    path = []
    while end is not None:
        path.append(end)
        end = previous[end]
    path.reverse()
    return path

# ===== DRAW =====
def draw_graph(G, paths):
    pos = nx.kamada_kawai_layout(G)
    plt.figure(figsize=(14,8))

    nx.draw(G, pos, with_labels=False, node_size=800, node_color='skyblue')
    nx.draw_networkx_labels(G, pos, labels=node_names, font_size=8)

    for path in paths:
        edges = list(zip(path, path[1:]))
        nx.draw_networkx_edges(G, pos, edgelist=edges, edge_color='red', width=3)

    st.pyplot(plt)

# ===== MAIN =====
def main():
    st.title("💊 Medicine Locator & Generic Alternatives")

    meds_input = st.text_input("Enter medicines (comma separated)")
    location_input = st.text_input("Enter location")

    if st.button("Find Medicines"):
        if not meds_input or not location_input:
            st.warning("Enter all fields")
            return

        meds = [m.strip().lower() for m in meds_input.split(",")]
        generic_meds = [medicine_to_generic.get(m, m) for m in meds]

        st.subheader("Generic Alternatives")
        for m, g in zip(meds, generic_meds):
            st.write(f"{m} → {g}")

        # Find source
        source = None
        for k, v in node_names.items():
            if v.lower() == location_input.lower():
                source = k

        if source is None:
            st.error("Invalid location")
            return

        G = build_graph()
        distances, previous = dijkstra(G, source)

        paths = []

        for med in generic_meds:
            best = None

            for node, store in store_nodes.items():
                if med in store_inventory[store]:
                    path = reconstruct_path(previous, source, node)
                    dist = distances[node]

                    if best is None or dist < best["dist"]:
                        best = {"store": store, "path": path, "dist": dist}

            if best:
                st.success(f"{med} → {best['store']} (Distance: {best['dist']})")
                st.write("Path:", " → ".join(node_names[n] for n in best["path"]))
                paths.append(best["path"])
            else:
                st.error(f"{med} not found")

        if paths:
            draw_graph(G, paths)

if __name__ == "__main__":
    main()