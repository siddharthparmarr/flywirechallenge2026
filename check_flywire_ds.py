from caveclient import CAVEclient

client = CAVEclient()
try:
    datasets = client.info.get_datastacks()
    print("Available datastacks:")
    for ds in datasets:
        print(f" - {ds}")
except Exception as e:
    print("Error:", e)
