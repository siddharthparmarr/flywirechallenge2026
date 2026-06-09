from caveclient import CAVEclient
import pandas as pd

DATASTACK_NAME = "flywire_fafb_public"
VERSION = 783

print(f"Connecting to official CAVE datastack: '{DATASTACK_NAME}'...")
client = CAVEclient(DATASTACK_NAME)

# Load your 305 matched neurons
sol_df = pd.read_csv("flywire_circuit_solution.csv")
fafb_ids = sol_df["FAFB"].astype(int).tolist()

print(f"\nQuerying biological profiles for your 305 matched neurons at Version {VERSION}...")

# 1. Fetch cell type names from the primary annotation table using 'valid_id'
try:
    print(" -> Fetching classifications from 'hierarchical_neuron_annotations'...")
    annotations_df = client.materialize.query_table(
        "hierarchical_neuron_annotations",
        filter_in_dict={"valid_id": fafb_ids},
        materialization_version=VERSION
    )
    # Rename 'valid_id' to 'FAFB_ID' to make merging intuitive later
    if not annotations_df.empty:
        annotations_df.rename(columns={"valid_id": "FAFB_ID"}, inplace=True)
except Exception as e:
    print(f"    Annotation query warning: {e}")
    annotations_df = pd.DataFrame()

# 2. Fetch basic structural neuron summaries using 'valid_id'
try:
    print(" -> Fetching neurotransmitter properties from 'neuron_information_v2'...")
    info_df = client.materialize.query_table(
        "neuron_information_v2",
        filter_in_dict={"valid_id": fafb_ids},
        materialization_version=VERSION
    )
    if not info_df.empty:
        info_df.rename(columns={"valid_id": "FAFB_ID"}, inplace=True)
except Exception as e:
    print(f"    Information query warning: {e}")
    info_df = pd.DataFrame()

print("\n================== BIOLOGICAL PROFILE RESULTS ==================")

if not annotations_df.empty:
    print(f"\nFound cell classifications for {len(annotations_df)} neurons:")
    # Print out the exact columns we got back to see what metadata tags look like
    print("Available metadata labels:", list(annotations_df.columns))
    if "cell_type" in annotations_df.columns:
        print("\nTop Cell Types found:")
        print(annotations_df["cell_type"].value_counts().head(10))

if not info_df.empty:
    print(f"\nRetrieved transmitter profiles for {len(info_df)} neurons:")
    if "nt_predicted" in info_df.columns:
        print(info_df["nt_predicted"].value_counts())

# Merge datasets safely on FAFB_ID
if not annotations_df.empty and not info_df.empty:
    combined_bio = pd.merge(annotations_df, info_df, on="FAFB_ID", how="outer")
    combined_bio.to_csv("final_circuit_biology.csv", index=False)
    print("\n🎉 SUCCESS! Full biological overview saved to 'final_circuit_biology.csv'")
else:
    print("\nNo data fetched. Let's inspect the column layout manually if needed.")
