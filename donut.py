import matplotlib.pyplot as plt
import pandas as pd

# Data from your exact run
data = {
    'Functional_Group': [
        'Local Interneurons / Central Unclassified',
        'Visual Feature Detection & Optic',
        'Motor Command & Descending',
        'Sensory Ingress (Odor/Taste/Wind)',
        'Central Navigation (CX)'
    ],
    'Count': [170, 92, 19, 17, 7]
}

df = pd.DataFrame(data)

# Modern, clean color palette for neuro-papers
colors = ['#2b5c8f', '#4682b4', '#68bb59', '#e6a15c', '#d95f02']

# Plotting the Donut Chart
plt.figure(figsize=(10, 7), dpi=300)
wedges, texts, autotexts = plt.pie(
    df['Count'], 
    labels=df['Functional_Group'],
    autopct='%1.1f%%',
    startangle=140, 
    colors=colors,
    pctdistance=0.82,
    textprops=dict(color="black", fontsize=10)
)

# Style the inner circle to turn the pie into a donut chart
centre_circle = plt.Circle((0,0), 0.65, fc='white')
fig = plt.gcf()
fig.gca().add_artist(centre_circle)

# Clean up percentage text font weights
for autotext in autotexts:
    autotext.set_fontsize(9)
    autotext.set_weight('bold')

plt.title('Functional Composition of the 305 Invariant Core Neurons', fontsize=14, pad=20, weight='bold')
plt.tight_layout()

# Save figure for thesis document
plt.savefig('invariant_core_donut_chart.png', bbox_inches='tight')
print("🎉 Success! Donut chart saved as 'invariant_core_donut_chart.png'")
