import os
import pandas as pd
import networkx as nx
from pyvis.network import Network

# 1. Define file paths (Ensure both files are in your script folder!)
emp_file = "Skills_For_Change_Complete_Workflow_Employment_5000.xlsx"
mh_file = "Skills_For_Change_Complete_Workflow_Mental_Health_5000.xlsx"

if not os.path.exists(emp_file) or not os.path.exists(mh_file):
    raise FileNotFoundError("Please ensure both the Employment and Mental Health Excel files exist in this folder.")

print("Reading and parsing multi-service datasets...")
# header=3 skips the professional metadata/title lines seamlessly
df_emp_clients = pd.read_excel(emp_file, sheet_name="1_Client_Intake_Assessment", header=3)
df_placements = pd.read_excel(emp_file, sheet_name="3_Job_Matching_Employer_Relations", header=3)
df_mh_intake = pd.read_excel(mh_file, sheet_name="1_Clinical_Intake_Triage", header=3)
df_mh_outcomes = pd.read_excel(mh_file, sheet_name="4_Clinical_Outcomes_Exits", header=3)

# 2. Initialize the Global Graph
G = nx.Graph()

print("Weaving multi-service intersections...")

# 3. Step 1: Ingest Mental Health Domain (Limit to first 40 for a clean visualization)
for _, row in df_mh_intake.head(40).iterrows():
    client_id = str(row['Client_ID'])
    acuity = f"Acuity: {row['Triage_Acuity_Level']}"
    lang = f"Lang: {row['Preferred_Language']}"
    
    # Add Client (Node color/group will be customized in the layout)
    G.add_node(client_id, label=client_id, group='Client', title=f"Age: {row['Age']}")
    
    # Connect to Mental Health attributes
    G.add_node(acuity, label=acuity, group='MentalHealth_Acuity')
    G.add_edge(client_id, acuity, relation='TRIAGED_AS')
    
    G.add_node(lang, label=lang, group='Language')
    G.add_edge(client_id, lang, relation='SPEAKS')

# 4. Step 2: Tie in corresponding Mental Health Exits
for _, row in df_mh_outcomes.iterrows():
    client_id = str(row['Client_ID'])
    # Only map if this client is part of our visual graph subset
    if client_id in G.nodes:
        status = f"MH Exit: {row['Discharge_Status']}"
        G.add_node(status, label=status, group='MentalHealth_Outcome')
        G.add_edge(client_id, status, relation='DISCHARGED_AS')
        
        # Track cross-service referrals explicitly
        if str(row['Referral_To_Employment_Made']) == 'Yes':
            emp_ref_node = "Internal Employment Referral"
            G.add_node(emp_ref_node, label=emp_ref_node, group='Cross_Service_Bridge')
            G.add_edge(client_id, emp_ref_node, relation='REFERRED_TO')

# 5. Step 3: Ingest Employment Data to find cross-linked overlaps
for _, row in df_emp_clients.iterrows():
    client_id = str(row['Client_ID'])
    
    # If this employment client also exists in our mental health visual subset, connect them!
    if client_id in G.nodes:
        program = str(row['Assigned_Program_Route'])
        barrier = f"Emp Barrier: {row['Primary_Barrier_Identified']}"
        
        G.add_node(program, label=program, group='Employment_Program')
        G.add_edge(client_id, program, relation='ENROLLED_IN')
        
        G.add_node(barrier, label=barrier, group='Employment_Barrier')
        G.add_edge(client_id, barrier, relation='HAS_BARRIER')

# 6. Step 4: Map Job Placements for overlapping clients
for _, row in df_placements.iterrows():
    proposed_client = str(row['Matching_Client_ID_Proposed'])
    if proposed_client in G.nodes and str(row['Placement_Status']) == 'Placed & Active':
        job_title = f"Job: {row['Job_Title']}"
        employer = str(row['Employer_Name'])
        
        G.add_node(job_title, label=job_title, group='Placement')
        G.add_node(employer, label=employer, group='Employer')
        
        G.add_edge(proposed_client, job_title, relation='HIRED_AS')
        G.add_edge(employer, job_title, relation='POSTED')

print("Generating interactive unified HTML ecosystem...")
# 7. Render Interactive HTML Dashboard
net = Network(height="800px", width="100%", bgcolor="#1a1a1a", font_color="white")
net.from_nx(G)

# Physics configuration to separate domains smoothly in 3D visual space
net.set_options('''
var options = {
  "physics": {
    "barnesHut": {
      "gravitationalConstant": -15000,
      "centralGravity": 0.1,
      "springLength": 140,
      "springConstant": 0.04
    },
    "stabilization": { "iterations": 150 }
  }
}
''')

output_html = "skills_for_change_unified_graph.html"
net.write_html(output_html)

print(f"\nSuccess! Open '{output_html}' in your browser to view the cross-service ecosystem.")