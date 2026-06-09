import pandas as pd


def get_profiles(filename, name):
    print(f"Profiling {name}...")
    df = pd.read_csv(
        filename, dtype={"source neuron id": str, "target neuron id": str}
    )

    out_deg = df["source neuron id"].value_counts()
    in_deg = df["target neuron id"].value_counts()

    all_nodes = set(df["source neuron id"]).union(set(df["target neuron id"]))

    # Build a rapid dictionary lookup for (in, out)
    profiles = {}
    for node in all_nodes:
        i = int(in_deg.get(node, 0))
        o = int(out_deg.get(node, 0))
        # Skip isolated nodes with no connections
        if i == 0 and o == 0:
            continue
        profiles[node] = (i, o)

    return profiles


# Load profiles for all datasets
files = {
    "FAFB": "fafb_783_edge_list.csv",
    "BANC": "banc_626_edge_list.csv",
    "MANC": "manc_1.2.1_edge_list.csv",
    "MAOL": "maol_1.1_edge_list.csv",
    "MCNS": "mcns_0.9_edge_list.csv",
}

all_profiles = {name: get_profiles(path, name) for name, path in files.items()}

print("\n--- Finding Shared Structural Signatures ---")

# Convert profiles to a map of: fingerprint -> list of node_ids
def invert_profile(profile_dict):
    inverted = {}
    for node, fp in profile_dict.items():
        inverted.setdefault(fp, []).append(node)
    return inverted


inverted_profiles = {
    name: invert_profile(prof) for name, prof in all_profiles.items()
}

# Let's test the hypothesis: MCNS, FAFB, BANC triplet
triplet = ["MCNS", "FAFB", "BANC"]
g1, g2, g3 = triplet

# Find fingerprints present in all three
fp1 = set(inverted_profiles[g1].keys())
fp2 = set(inverted_profiles[g2].keys())
fp3 = set(inverted_profiles[g3].keys())

common_fps = fp1.intersection(fp2).intersection(fp3)

# Calculate upper bound of N for this triplet
potential_N = 0
for fp in common_fps:
    # The max possible matches for a specific degree structure is limited
    # by the dataset that has the fewest copies of it.
    potential_N += min(
        len(inverted_profiles[g1][fp]),
        len(inverted_profiles[g2][fp]),
        len(inverted_profiles[g3][fp]),
    )

print(
    f"Max theoretical shared neurons (N) for {triplet}: {potential_N} candidate positions"
)
