import pandas as pd


def get_profiles(filename, name):
    print(f"Profiling {name}...")
    df = pd.read_csv(
        filename, dtype={"source neuron id": str, "target neuron id": str}
    )
    out_deg = df["source neuron id"].value_counts()
    in_deg = df["target neuron id"].value_counts()
    all_nodes = set(df["source neuron id"]).union(set(df["target neuron id"]))

    profiles = {}
    for node in all_nodes:
        i, o = int(in_deg.get(node, 0)), int(out_deg.get(node, 0))
        if i == 0 and o == 0:
            continue
        profiles[node] = (i, o)
    return profiles


# Load profiles
files = {
    "FAFB": "fafb_783_edge_list.csv",
    "BANC": "banc_626_edge_list.csv",
    "MCNS": "mcns_0.9_edge_list.csv",
}
all_profiles = {name: get_profiles(path, name) for name, path in files.items()}


def get_unique_fingerprints(profile_dict):
    # Count occurrences of each fingerprint
    counts = {}
    for node, fp in profile_dict.items():
        counts[fp] = counts.get(fp, 0) + 1
    # Return only fingerprints that appear EXACTLY once
    return {fp for fp, count in counts.items() if count == 1}


print("\n--- Identifying Uniquely Matchable Anchors ---")
unique_fps = {name: get_unique_fingerprints(prof) for name, prof in all_profiles.items()}

# Find fingerprints that are completely unique (count=1) in ALL THREE datasets
perfect_anchors = (
    unique_fps["FAFB"]
    .intersection(unique_fps["BANC"])
    .intersection(unique_fps["MCNS"])
)

print(f"Found {len(perfect_anchors)} unique anchor fingerprints!")

# Map the actual Node IDs for these perfect anchors
anchor_mapping = []
for fp in list(perfect_anchors)[:10]:  # Let's print the first 10 to see them
    node_fafb = [n for n, f in all_profiles["FAFB"].items() if f == fp][0]
    node_banc = [n for n, f in all_profiles["BANC"].items() if f == fp][0]
    node_mcns = [n for n, f in all_profiles["MCNS"].items() if f == fp][0]
    print(f"Fingerprint {fp} -> FAFB: {node_fafb} | BANC: {node_banc} | MCNS: {node_mcns}")
