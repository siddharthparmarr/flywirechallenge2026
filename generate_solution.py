import pandas as pd

print("Loading data...")
df_fafb = pd.read_csv("fafb_783_edge_list.csv", dtype=str)
df_banc = pd.read_csv("banc_626_edge_list.csv", dtype=str)
df_mcns = pd.read_csv("mcns_0.9_edge_list.csv", dtype=str)

# --- 1. Rebuild Anchor Map ---
def get_profiles(df):
    out_deg = df["source neuron id"].value_counts()
    in_deg = df["target neuron id"].value_counts()
    all_nodes = set(df["source neuron id"]).union(set(df["target neuron id"]))
    return {n: (int(in_deg.get(n, 0)), int(out_deg.get(n, 0))) for n in all_nodes}

print("Identifying anchors...")
prof_fafb = get_profiles(df_fafb)
prof_banc = get_profiles(df_banc)
prof_mcns = get_profiles(df_mcns)

unique_fafb = {fp for fp, c in pd.Series(list(prof_fafb.values())).value_counts().items() if c == 1}
unique_banc = {fp for fp, c in pd.Series(list(prof_banc.values())).value_counts().items() if c == 1}
unique_mcns = {fp for fp, c in pd.Series(list(prof_mcns.values())).value_counts().items() if c == 1}
common_fps = unique_fafb.intersection(unique_banc).intersection(unique_mcns)

anchor_map = {} # FAFB -> (BANC, MCNS)
banc_to_anchor_idx = {}
mcns_to_anchor_idx = {}
fafb_to_anchor_idx = {}

for idx, fp in enumerate(common_fps):
    n_fafb = [n for n, f in prof_fafb.items() if f == fp][0]
    n_banc = [n for n, f in prof_banc.items() if f == fp][0]
    n_mcns = [n for n, f in prof_mcns.items() if f == fp][0]
    anchor_map[n_fafb] = (n_banc, n_mcns)
    
    # Track anchor index (0 to 302) for vectorization
    fafb_to_anchor_idx[n_fafb] = idx
    banc_to_anchor_idx[n_banc] = idx
    mcns_to_anchor_idx[n_mcns] = idx

# --- 2. Build Connectivity Signatures to Anchors ---
def build_signatures(df, src_col, tgt_col, anchor_idx_dict):
    """Maps non-anchor nodes to their specific anchor connections."""
    # Filter for edges involving anchors
    df_edges = df[df[src_col].isin(anchor_idx_dict) | df[tgt_col].isin(anchor_idx_dict)].copy()
    
    signatures = {} # node -> set of (anchor_index, direction)
    
    for _, row in df_edges.iterrows():
        src, tgt = row[src_col], row[tgt_col]
        
        # If source is an anchor, target is a neighbor receiving an input
        if src in anchor_idx_dict and tgt not in anchor_idx_dict:
            signatures.setdefault(tgt, set()).add((anchor_idx_dict[src], "in"))
            
        # If target is an anchor, source is a neighbor sending an output
        if tgt in anchor_idx_dict and src not in anchor_idx_dict:
            signatures.setdefault(src, set()).add((anchor_idx_dict[tgt], "out"))
            
    # Convert sets to frozen sets so they can be dict keys/hashed
    return {node: frozenset(sig) for node, sig in signatures.items()}

print("Building anchor connection vectors...")
sig_fafb = build_signatures(df_fafb, "source neuron id", "target neuron id", fafb_to_anchor_idx)
sig_banc = build_signatures(df_banc, "source neuron id", "target neuron id", banc_to_anchor_idx)
sig_mcns = build_signatures(df_mcns, "source neuron id", "target neuron id", mcns_to_anchor_idx)

# --- 3. Match Signatures Across Datasets ---
def invert_sigs(sig_dict):
    inverted = {}
    for node, sig in sig_dict.items():
        inverted.setdefault(sig, []).append(node)
    return inverted

inv_fafb = invert_sigs(sig_fafb)
inv_banc = invert_sigs(sig_banc)
inv_mcns = invert_sigs(sig_mcns)

print("Aligning matched entities...")
final_rows = []

# First, add our guaranteed 303 anchors to the final list
for fafb_id, (banc_id, mcns_id) in anchor_map.items():
    final_rows.append({"FAFB": fafb_id, "BANC": banc_id, "MCNS": mcns_id})

# Next, find matching signatures for neighbors
shared_sigs = set(inv_fafb.keys()).intersection(set(inv_banc.keys())).intersection(set(inv_mcns.keys()))

for sig in shared_sigs:
    nodes_fafb = inv_fafb[sig]
    nodes_banc = inv_banc[sig]
    nodes_mcns = inv_mcns[sig]
    
    # Clean 1:1:1 matches maximize safety and structural alignment accuracy
    if len(nodes_fafb) == 1 and len(nodes_banc) == 1 and len(nodes_mcns) == 1:
        final_rows.append({
            "FAFB": nodes_fafb[0],
            "BANC": nodes_banc[0],
            "MCNS": nodes_mcns[0]
        })

# --- 4. Export Deliverable ---
solution_df = pd.DataFrame(final_rows)
solution_df.to_csv("flywire_circuit_solution.csv", index=False)

print(f"\n SUCCESS! Created 'flywire_circuit_solution.csv'")
print(f"Total Matched Isomorphic Neurons (N): {len(solution_df)}")
