from caveclient import CAVEclient

DATASTACK_NAME = "flywire_fafb_sandbox"
client = CAVEclient(DATASTACK_NAME)

try:
    print("Datastack Name:", client.datastack_name)
    print("Connected Server:", client.server_address)
    
    # Check what the info service says about the available materialization systems
    info = client.info.get_datastack_info()
    print("\n--- DATASTACK INFO ---")
    print(f"Analysis Version: {info.get('analysis_version')}")
    print(f"Viewer Site: {info.get('viewer_site')}")
    print(f"Description: {info.get('description')}")
    
except Exception as e:
    print("Error querying info service:", e)
