import pandas as pd

# 1. Reload the edge lists (we need the connections now, not just degrees)
print("Loading edge lists...")
df_fafb = pd.read_csv(
    "fafb_783_edge_list.csv",
    dtype={"source neuron id": str, "target neuron id": str},
)
df_banc = pd.read_csv(
    "banc_626_edge_list.csv",
    dtype={"source neuron id": str, "target neuron id": str},
)
df_mcns = pd.read_csv(
    "mcns_0.9_edge_list.csv",
    dtype={"source neuron id": str, "target neuron id": str},
)

# 2. Hardcode or regenerate your anchor dictionary from the previous step
# (For the sake of the script script, we rebuild the 1:1:1 mapping directly)


def get_profiles(df):
    out_deg = df["source neuron id"].value_counts()
    in_deg = df["target neuron id"].value_counts()
    all_nodes = set(df["source neuron id"]).union(set(df["target neuron id"]))
    return {
        node: (int(in_deg.get(node, 0)), int(out_deg.get(node, 0)))
        for node in all_nodes
    }


print("Re-indexing node profiles...")
prof_fafb = get_profiles(df_fafb)
prof_banc = get_profiles(df_banc)
prof_mcns = get_profiles(df_mcns)


def get_unique_fps(prof):
    counts = {}
    for n, fp in prof.items():
        counts[fp] = counts.get(fp, 0) + 1
    return {fp for fp, count in counts.items() if count == 1}


anchors_fps = (
    get_unique_fps(prof_fafb)
    .intersection(get_unique_fps(prof_banc))
    .intersection(get_unique_fps(prof_mcns))
)

# Build a fast mapping dictionary for our 303 anchors
# Key: FAFB_ID -> Values: (BANC_ID, MCNS_ID)
anchor_map = {}
for fp in anchors_fps:
    n_fafb = [n for n, f in prof_fafb.items() if f == fp][0]
    n_banc = [n for n, f in prof_banc.items() if f == fp][0]
    n_mcns = [n for n, f in prof_mcns.items() if f == fp][0]
    anchor_map[n_fafb] = (n_banc, n_mcns)

print(f"Loaded {len(anchor_map)} anchor pairs into memory.")

# 3. Propagate: Find all edges connecting anchors to other nodes
print("\n--- Expanding Local Network Around Anchors ---")

# Pull out all rows where BOTH source and target are linked to our anchor network,
# or where an anchor is connecting to an unmapped candidate.
anchors_fafb = set(anchor_map.keys())
anchors_banc = set(v[0] for v in anchor_map.values())
anchors_mcns = set(v[1] for v in anchor_map.values())

# Filter edge lists down to lines containing at least one anchor node
sub_fafb = df_fafb[
    df_fafb["source neuron id"].isin(anchors_fafb)
    | df_fafb["target neuron id"].isin(anchors_fafb)
]
sub_banc = df_banc[
    df_banc["source neuron id"].isin(anchors_banc)
    | df_banc["target neuron id"].isin(anchors_banc)
]
sub_mcns = df_mcns[
    df_mcns["source neuron id"].isin(anchors_mcns)
    | df_mcns["target neuron id"].isin(anchors_mcns)
]

print(f"FAFB local anchor edges: {len(sub_fafb)}")
print(f"BANC local anchor edges: {len(sub_banc)}")
print(f"MCNS local anchor edges: {len(sub_mcns)}")

# Collect the immediate neighbors of our anchors
neighbors_fafb = set(sub_fafb["source neuron id"]).union(
    set(sub_fafb["target neuron id"])
) - anchors_fafb
print(f"Found {len(neighbors_fafb)} immediate neighbor candidates in FAFB.")
