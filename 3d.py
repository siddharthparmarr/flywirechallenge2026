import navis
import fafbseg
import pandas as pd

# Load your solution
df = pd.read_csv("annotated_circuit_solution.csv")

# Pull out the Descending Neurons
dn_df = df[df['Assigned_Label'].str.contains('DN', case=False, na=False)]
target_ids = dn_df['FAFB'].astype(int).tolist()[:5] 

print(f"📡 Fetching 3D skeletons for FAFB IDs: {target_ids}")

# Fetch skeletons from the FlyWire server
skeletons = fafbseg.flywire.get_skeletons(target_ids)

# --- THE UPDATE: Assign to a figure object and call .show() ---
fig = navis.plot3d(skeletons, backend='plotly')
fig.show()
