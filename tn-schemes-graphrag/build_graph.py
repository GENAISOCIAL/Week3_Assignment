# build_graph.py
import json, csv
import networkx as nx
from pyvis.network import Network

data = json.load(open("parsed.json", encoding="utf-8"))
G = nx.DiGraph()
triples = []

def add(subject, relation, obj):
    if subject and obj:
        G.add_edge(subject, obj, relation=relation)
        triples.append((subject, relation, obj))

for s in data:
    scheme = s.get("Scheme Title/Name", "").strip()
    if not scheme:
        continue
    G.add_node(scheme, type="Scheme")
    add(s.get("Concerned Department"), "OFFERS", scheme)
    add(scheme, "BENEFITS", s.get("Beneficiaries"))
    add(scheme, "PROVIDES", s.get("Types of Benefits"))
    add(scheme, "SPONSORED_BY", s.get("Sponsered By"))

with open("triples.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([("Subject", "Relation", "Object")] + triples)

net = Network(height="800px", width="100%", directed=True)
for n in G.nodes:
    net.add_node(n, label=n)
for u, v, d in G.edges(data=True):
    net.add_edge(u, v, title=d["relation"], label=d["relation"])
net.write_html("graph.html")

print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())
print("Triples saved:", len(triples))