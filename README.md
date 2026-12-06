# Fraud-Ring-Detecting-Circular-Transaction-Patterns-with-Neo4j
Exploratory graph-analytics project modeling bank transactions as a Neo4j property graph, using Cypher and community detection to surface suspicious transaction cycles ( Influenced by by Neo4j's fraud/KYC use cases.)
# FraudRing — Graph-Based Fraud Detection with Neo4j

A beginner-level project that models bank transactions as a **property graph** in Neo4j and uses **community detection** to surface suspicious, tightly-connected clusters of accounts (fraud rings).

## Why graphs for fraud?
Fraud is fundamentally a *connected-data* problem. Fraudsters share accounts, devices, and transaction chains. A graph represents these relationships natively, making circular money flows and dense clusters visible in ways a flat relational table cannot.

## Tech stack
- Python 3.10+
- Neo4j Desktop or Neo4j Aura Free
- `neo4j` Python driver
- `pandas`
- `networkx` (for offline graph analysis)
- `streamlit` (for the interactive dashboard)

## Setup
1. Clone this repo
2. `pip install -r requirements.txt`
3. Start a Neo4j instance (Desktop or Aura Free)
4. Copy `.env.example` to `.env` and fill in your Neo4j credentials
5. Run the graph builder: `python src/graph_builder.py`
6. Launch the dashboard: `streamlit run src/dashboard.py`

## What it demonstrates
- Ingesting CSV data into a Neo4j graph
- Writing Cypher to create `(:Account)` nodes and `[:TRANSFERRED_TO]` relationships
- Running Louvain community detection to flag suspicious clusters
- Visualizing a planted 6-account circular fraud ring

## Exploring the graph in Neo4j Browser

The file `queries.md` contains ready-to-run Cypher queries you can paste directly into **Neo4j Browser** to explore the graph interactively. These queries let you:

1. **Detect circular transaction chains** — find paths of 3+ hops that return to the originating account, a classic signature of money-laundering rings.
2. **Flag high-outflow accounts** — identify accounts sending money to 4+ distinct recipients, a pattern common in layering/fraud schemes.
3. **Visualize the planted fraud ring** — isolate and display the 6-account circular ring (ACC-0001 through ACC-0006) used as a test case in this project.

These queries are optional but recommended — they let you see the graph structure and fraud patterns visually in Neo4j Browser, complementing the programmatic analysis done in `graph_builder.py`.

## Relevance to Neo4j
This project mirrors Neo4j's documented fraud detection and KYC use case, where connected data (accounts, transactions, shared attributes) is analyzed as a graph to reveal circular transactions and dense clusters.

## Future work
- Integrate GraphRAG for natural-language querying of the fraud graph
- Add link prediction to flag likely future fraudulent connections
- Scale to larger, more realistic transaction datasets
