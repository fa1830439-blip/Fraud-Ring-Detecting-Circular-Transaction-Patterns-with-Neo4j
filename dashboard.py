"""
FraudRing Dashboard - Streamlit UI for exploring the fraud graph
and community detection results.
"""
import os
import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")

st.set_page_config(page_title="FraudRing Dashboard", layout="wide")
st.title("FraudRing: Graph-Based Fraud Detection")
st.markdown("Explore transaction graphs and suspicious community clusters built with Neo4j.")

@st.cache_data
def load_csv():
    accounts = pd.read_csv("data/accounts.csv")
    txns = pd.read_csv("data/transactions.csv")
    return accounts, txns

accounts, txns = load_csv()

st.sidebar.header("Filters")
min_amount = st.sidebar.slider("Min transaction amount", 0, 10000, 0)
selected_region = st.sidebar.multiselect("Region", options=accounts['region'].unique(), default=list(accounts['region'].unique()))

filtered = txns[txns['amount'] >= min_amount]
filtered = filtered[filtered['sender'].isin(accounts[accounts['region'].isin(selected_region)]['account_id'])]

st.subheader("Transaction Summary")
st.write(f"Total transactions: {len(filtered)}")
st.write(f"Total accounts involved: {filtered['sender'].nunique() + filtered['receiver'].nunique()}")

# Build networkx graph for offline visualization
G = nx.DiGraph()
for _, row in filtered.iterrows():
    G.add_edge(row['sender'], row['receiver'], weight=row['amount'])

st.subheader("Transaction Network")
fig, ax = plt.subplots(figsize=(12, 8))
pos = nx.spring_layout(G, k=0.5, seed=42)
nx.draw_networkx_nodes(G, pos, node_size=300, node_color='lightblue', ax=ax)
nx.draw_networkx_edges(G, pos, edge_color='gray', alpha=0.5, ax=ax)
nx.draw_networkx_labels(G, pos, font_size=7, ax=ax)
st.pyplot(fig)

st.subheader("Suspicious Circular Chains")
with st.expander("Run Cypher query for cycles (requires Neo4j connection)"):
    if st.button("Connect and detect cycles"):
        try:
            driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
            with driver.session() as session:
                result = session.run("""
                    MATCH path = (a:Account)-[:TRANSFERRED_TO*3..]->(a)
                    RETURN path LIMIT 10
                """)
                st.write([r["path"] for r in result])
            driver.close()
        except Exception as e:
            st.error(f"Could not connect to Neo4j: {e}")
