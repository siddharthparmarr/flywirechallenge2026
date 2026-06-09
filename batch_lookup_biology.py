import pandas as pd
from fafbseg import flywire

print("📖 Step 1: Loading your 305 matched isomorphic neurons...")
try:
    sol_df = pd.read_csv("flywire_circuit_solution.csv")
except FileNotFoundError:
    print("❌ Error: 'flywire_circuit_solution.csv' not found. Please run generate_solution.py first.")
    exit()

# Extract the FAFB root IDs
fafb_ids = sol_df["FAFB"].astype(int).tolist()
print(f"Loaded {len(fafb_ids)} target IDs to identify.")

print("\n📡 Step 2: Initializing public connection to FlyWire Materialization 783...")
flywire.set_default_dataset('public')
VERSION = 783

# Storage for compilation
biological_records = []

print("\n🔬 Starting Automated Biological Identification Pipeline...")
print("-" * 75)

for idx, target_id in enumerate(fafb_ids, start=1):
    record = {
        "FAFB_ID": str(target_id),
        "Identity_Source": "Unclassified",
        "Assigned_Label": "Morphologically unclassified target neuron"
    }
    
    try:
        # Path A: Check community text tags first
        meta_comm = flywire.search_community_annotations(target_id, materialization=VERSION)
        if not meta_comm.empty and 'tag' in meta_comm.columns and pd.notna(meta_comm['tag'].values[0]):
            tag_label = meta_comm['tag'].values[0]
            print(f"[{idx}/305] ID {target_id} ──> [Community Tag] {tag_label}")
            record["Identity_Source"] = "Community Tag"
            record["Assigned_Label"] = tag_label
            biological_records.append(record)
            continue
            
        # Path B: Fallback to official hierarchical consensus annotations
        meta_official = flywire.search_annotations(target_id, materialization=VERSION)
        if not meta_official.empty:
            row = meta_official.iloc[0]
            
            # Pull the descriptive fields from the table schema
            cell_type = row.get('cell_type') if pd.notna(row.get('cell_type')) else None
            hemibrain = row.get('hemibrain_type') if pd.notna(row.get('hemibrain_type')) else None
            superclass = row.get('super_class') if pd.notna(row.get('super_class')) else "Unknown Class"
            
            label = cell_type or hemibrain or f"Unclassified {superclass}"
            print(f"[{idx}/305] ID {target_id} ──> [Consensus Registry] {label}")
            record["Identity_Source"] = "Consensus Registry"
            record["Assigned_Label"] = label
        else:
            print(f"[{idx}/305] ID {target_id} ──> Morphologically unclassified")
            
    except Exception as e:
        print(f"[{idx}/305] ID {target_id} ──> Lookup failed: {e}")
        record["Identity_Source"] = "Failed"
        record["Assigned_Label"] = f"Error: {str(e)}"
        
    biological_records.append(record)
print("-" * 75)
print("💾 Step 3: Compiling results into final spreadsheet...")

# Ensure biological records are turned into a dataframe
bio_df = pd.DataFrame(biological_records)

# --- THE FIX: Force both joining columns to be strings to prevent datatype mismatches ---
sol_df["FAFB"] = sol_df["FAFB"].astype(str)
bio_df["FAFB_ID"] = bio_df["FAFB_ID"].astype(str)

# Run the merge safely
final_matrix = pd.merge(sol_df, bio_df, left_on="FAFB", right_on="FAFB_ID", how="left").drop(columns=["FAFB_ID"])

final_matrix.to_csv("annotated_circuit_solution.csv", index=False)
print("\n🎉 ANALYSIS COMPLETE!")
print("Saved matching IDs with their biological labels to: 'annotated_circuit_solution.csv'")
