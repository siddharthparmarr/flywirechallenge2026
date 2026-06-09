from caveclient import CAVEclient
import pandas as pd

# 1. Initialize the client with your datastack name
# Replace 'flywire_v1' with whatever string dropped out of Step 1
DATASTACK_NAME = "flywire_fafb_sandbox"
client = CAVEclient(DATASTACK_NAME)

print("Loading your 305 matched neurons...")
sol_df = pd.read_csv("flywire_circuit_solution.csv")

# Extract your unique FAFB IDs as integers (CAVE handles them as ints, not strings)
fafb_ids = sol_df["FAFB"].astype(int).tolist()

print(f"Querying Codex metadata for {len(fafb_ids)} neurons...")

try:
    # Query the cell type and functional annotation table
    # 'extended_core_latest' or 'cell_type_v1' are common tables depending on the release
    # Let's query the generalized neurotransmitter and cell type views
    
    # We fetch the primary cell type classifications
    ct_df = client.materialize.query_table(
        "cell_types",  # Note: table name may vary slightly based on datastack info
        filter_in_dict={"pt_root_id": fafb_ids}
    )
    
    # We fetch predicted neurotransmitters
    nt_df = client.materialize.query_table(
        "nt_predictions", 
        filter_in_dict={"pt_root_id": fafb_ids}
    )
    
    print("\n--- BIOLOGICAL SUMMARY ---")
    print(f"Successfully retrieved metadata for {len(ct_df)} out of 305 neurons.")
    
    if not ct_df.empty:
        print("\nTop Cell Types in your circuit:")
        print(ct_df["cell_type"].value_counts().head(10))
        
    if not nt_df.empty:
        print("\nNeurotransmitter Profiles:")
        print(nt_df["nt_predicted"].value_counts())
        
    # Merge and save for your scientific report
    # merging on the root ID column
    summary = ct_df.merge(nt_df, on="pt_root_id", how="outer")
    summary.to_csv("circuit_biological_metadata.csv", index=False)
    print("\nSaved comprehensive biological profile to 'circuit_biological_metadata.csv'")

except Exception as e:
    print("\nCould not pull direct tables. Let's try checking the info service:")
    print(e)
    print("\nTip: If table names differ, run `print(client.materialize.get_tables())` to see what tables are open to you.")
