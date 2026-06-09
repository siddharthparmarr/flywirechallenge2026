import collections
import pandas as pd


def profile_dataset(filename, name):
    print(f"Processing {name} ({filename})...")

    # Read columns efficiently using low_memory and specifying types
    df = pd.read_csv(
        filename, dtype={"source neuron id": str, "target neuron id": str}
    )

    # Calculate Out-Degrees (how many times a neuron is a source)
    out_degrees = df["source neuron id"].value_counts()

    # Calculate In-Degrees (how many times a neuron is a target)
    in_degrees = df["target neuron id"].value_counts()

    # Combine into a single DataFrame of unique neurons
    all_neurons = list(set(df["source neuron id"]).union(set(df["target neuron id"])))
    profile_df = pd.DataFrame(index=all_neurons)
    profile_df["in_degree"] = in_degrees
    profile_df["out_degree"] = out_degrees

    # Fill NaNs with 0 (neurons that only have incoming or only outgoing connections)
    profile_df.fillna(0, inplace=True)
    profile_df = profile_df.astype(int)

    # Create a 'fingerprint' column as a tuple string e.g., "(5,12)"
    profile_df["fingerprint"] = profile_df.apply(
        lambda row: (row["in_degree"], row["out_degree"]), axis=1
    )

    print(f"  Total Unique Neurons: {len(profile_df)}")

    # Count how often each fingerprint appears
    fingerprint_counts = profile_df["fingerprint"].value_counts()

    return profile_df, fingerprint_counts


# --- Run profiling for your files ---
# (Update these paths to match your actual file locations if needed)
datasets = {
    "FAFB": "fafb_783_edge_list.csv",
    "BANC": "banc_626_edge_list.csv",
    "MANC": "manc_1.2.1_edge_list.csv",
    "MAOL": "maol_1.1_edge_list.csv",
    "MCNS": "mcns_0.9_edge_list.csv",
}

all_counts = {}
for name, filepath in datasets.items():
    _, counts = profile_dataset(filepath, name)
    all_counts[name] = counts

print("\n--- Profiling Complete ---")
