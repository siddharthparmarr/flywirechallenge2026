import pandas as pd

# Load the annotated dataset
df = pd.read_csv("annotated_circuit_solution.csv")

def categorize_neuron(label):
    label = str(label).lower()
    
    # 1. Motor Command Pipelines
    if 'dn' in label or 'motor neuron' in label or 'pharyngeal' in label:
        return 'Motor Command & Descending'
    # 2. Central Navigation Matrix
    elif 'epg' in label or 'delta7' in label or 'hdelta' in label or 'fb4' in label:
        return 'Central Navigation (CX)'
    # 3. Sensory Ingress
    elif any(x in label for x in ['dl1', 'dm6', 'dm5', 'dm4', 'al local', 'alln', 'jo-e', 'gustatory', 'sensory']):
        return 'Sensory Ingress (Odor/Taste/Wind)'
    # 4. Visual Feature Detection & Processing
    elif any(x in label for x in ['lc', 'lplc', 'llpc', 'tlp', 'pm', 'dm', 'tmy', 'mi1', 'lawf', 'lpi']):
        return 'Visual Feature Detection & Optic'
    # 5. Local Interneurons & Unclassified Central
    else:
        return 'Local Interneurons / Central Unclassified'

# Apply categorization
df['Functional_Group'] = df['Assigned_Label'].apply(categorize_neuron)

# Generate counts and percentages
summary = df['Functional_Group'].value_counts().to_frame('Count')
summary['Percentage'] = (summary['Count'] / len(df) * 100).round(1)

print("\n📈 FUNCTIONAL BREAKDOWN OF THE 305 INVARIANT CORE NEURONS")
print("=" * 65)
print(summary.to_string())
print("=" * 65)
