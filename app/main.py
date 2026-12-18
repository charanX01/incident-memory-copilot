
from hindsight_client import Hindsight

client = Hindsight(base_url="http://127.0.0.1:8888")

BANK_ID = "incident-memory-copilot"

# 1. Create or connect to our memory bank
client.create_bank(
    bank_id=BANK_ID,
    name="Incident Memory Copilot"
)

print("Connected to Hindsight!")

# 2. Store our first incident
incident = """
Incident ID: INC-001
System: Production application
Problem: Application cannot connect to the database.
Error: Database connection timeout.
Root Cause: Database connection pool exhausted.
Resolution: Increased the connection pool limit and restarted
the affected application service.
Outcome: Database connectivity restored.
"""

client.retain(
    bank_id=BANK_ID,
    content=incident,
    context="IT operations incident report"
)

print("INC-001 stored successfully!")

# 3. Recall a similar incident
results = client.recall(
    bank_id=BANK_ID,
    query="Production application experiencing database connection timeouts. Have we seen a similar incident before?"
)

print("\n--- RELEVANT PAST INCIDENTS ---")

for memory in results.results:
    print(memory.text)

if not results.results:
    print("No matching memories found.")

client.close()
