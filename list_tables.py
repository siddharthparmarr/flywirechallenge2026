from caveclient import CAVEclient

# Using the exact datastack name requested by your terminal logs
DATASTACK_NAME = "flywire_fafb_sandbox"

try:
    client = CAVEclient(DATASTACK_NAME)
    print("--- SUCCESS! Connected to Datastack ---")
    
    print("\nAvailable tables open for queries:")
    tables = client.materialize.get_tables()
    for t in tables:
        print(f" - {t}")
        
except Exception as e:
    print("\n--- Connection Error ---")
    print(e)
