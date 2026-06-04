import os
import pandas as pd
import networkx as nx
from pyvis.network import Network

# 1. Define the file name
excel_file = "Skills_For_Change_Complete_Workflow_Employment_5000.xlsx"

if not os.path.exists(excel_file):
    raise FileNotFoundError(f"Could not find '{excel_file}'. Ensure it is in this folder.")

print("Loading Excel sheets (skipping metadata title rows)...")
# FIX: header=3 tells pandas that the actual column names are on the 4th row (index 3)
df_clients = pd.read_excel(excel_file, sheet_name="1_Client_Intake_Assessment", header=3)
df_jobs = pd.read_excel(excel_file, sheet_name="3_Job_Matching_Employer_Relations", header=3)

# Verify columns loaded correctly
print("Client columns found:", df_clients.columns.tolist()[:3])

# 2. Initialize NetworkX Graph
G = nx.Graph()

print("Building Knowledge Graph nodes and edges...")

# 3. Populate Nodes and Edges from Client Data (First 30 rows for visual clarity)
for _, row in df_clients.head(30).iterrows():
    client_id = str(row['Client_ID'])
    barrier = str(row['Primary_Barrier_Identified'])
    program = str(row['Assigned_Program_Route'])
    
    # Add Client Node
    G.add_node(client_id, label=client_id, group='Client', title=f"CLB Level: {row['Language_Benchmark_CLB']}")
    
    # Add Barrier Node and link it
    G.add_node(barrier, label=barrier, group='Barrier')
    G.add_edge(client_id, barrier, relation='HAS_BARRIER')
    
    # Add Program Node and link it
    G.add_node(program, label=program, group='Program')
    G.add_edge(client_id, program, relation='ENROLLED_IN')

# 4. Populate Nodes and Edges from Job Matching Data
for _, row in df_jobs.head(30).iterrows():
    vacancy_id = str(row['Vacancy_ID'])
    employer = str(row['Employer_Name'])
    job_title = str(row['Job_Title'])
    proposed_client = str(row['Matching_Client_ID_Proposed'])
    
    # Add Vacancy and Employer Nodes
    G.add_node(vacancy_id, label=job_title, group='Vacancy', title=f"Wage: ${row['Hourly_Wage_Rate']}/hr")
    G.add_node(employer, label=employer, group='Employer')
    G.add_edge(employer, vacancy_id, relation='POSTED')
    
    # Connect client to vacancy if a match exists in our pool
    if proposed_client in G.nodes:
        G.add_edge(proposed_client, vacancy_id, relation='MATCHED_TO')

print("Generating interactive HTML visualization...")
# 5. Initialize Pyvis Network
net = Network(height="750px", width="100%", bgcolor="#222222", font_color="white")
net.from_nx(G)

# Apply standard physical layout options so nodes spread out cleanly
net.set_options('''
var options = {
  "physics": {
    "barnesHut": {
      "gravitationalConstant": -20000,
      "centralGravity": 0.15,
      "springLength": 120
    }
  }
}
''')

output_html = "skills_for_change_graph.html"
net.write_html(output_html)

print(f"\nSuccess! Run complete. Open '{output_html}' in your browser.")