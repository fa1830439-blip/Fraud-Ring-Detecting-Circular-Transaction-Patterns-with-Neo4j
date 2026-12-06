"""
FraudRing - builds a Neo4j property graph from transaction CSVs
and runs community detection to surface suspicious clusters.
"""
import os
from dotenv import load_dotenv
import pandas as pd
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")

def load_data():
    accounts = pd.read_csv("data/accounts.csv")
    txns = pd.read_csv("data/transactions.csv")
    return accounts, txns

def build_graph(driver, accounts, txns):
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")
        session.run("""
            UNWIND $rows AS row
            CREATE (:Account {
                id: row.account_id,
                holder_type: row.holder_type,
                region: row.region,
                kyc_flag: row.kyc_flag
            })
        """, rows=accounts.to_dict('records'))
        session.run("""
            UNWIND $rows AS row
            MATCH (a:Account {id: row.sender}), (b:Account {id: row.receiver})
            CREATE (a)-[:TRANSFERRED_TO {
                txn_id: row.txn_id,
                amount: row.amount,
                date: row.date,
                category: row.category
            }]->(b)
        """, rows=txns.to_dict('records'))

def detect_communities(driver):
    with driver.session() as session:
        session.run("""
            CALL gds.graph.project(
                'fraudGraph',
                'Account',
                {TRANSFERRED_TO: {orientation: 'NATURAL'}}
            )
        """)
        result = session.run("""
            CALL gds.louvain.stream('fraudGraph')
            YIELD nodeId, communityId
            RETURN gds.util.asNode(nodeId).id AS account, communityId
            ORDER BY communityId, account
        """)
        return [(r["account"], r["communityId"]) for r in result]

def main():
    accounts, txns = load_data()
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    build_graph(driver, accounts, txns)
    communities = detect_communities(driver)
    driver.close()
    print("Graph built. Communities detected:")
    for acc, comm in communities:
        print(f"  {acc} -> community {comm}")

if __name__ == "__main__":
    main()
