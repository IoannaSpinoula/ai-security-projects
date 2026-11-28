import requests
import random
import time

TARGET = "http://localhost"

# A pool of fake user agents to ensure distinct session IDs in our logs
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ReconBot/1.0",
    "curl/7.68.0",
    "python-requests/2.25.1",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/537.36",
    "Nmap Scripting Engine"
]

def run_reconnaissance(session):
    print("Running Reconnaissance...")
    paths = ["/", "/admin", "/login", "/robots.txt", "/.git/config"]
    for p in paths:
        session.get(f"{TARGET}{p}")
        time.sleep(0.1)

def run_credential_stuffing(session):
    print("Running Credential Stuffing...")
    session.get(f"{TARGET}/")
    for _ in range(3):
        creds = {"username": "admin", "password": f"Password{random.randint(1,99)}!"}
        session.post(f"{TARGET}/", data=creds)
        time.sleep(0.2)

def run_curious_insider(session):
    print("Running Curious Insider...")
    session.post(f"{TARGET}/", data={"username": "dev_user", "password": "123"})
    paths = ["/wiki/home", "/wiki/meeting-minutes", "/wiki/architecture"]
    for p in paths:
        session.get(f"{TARGET}{p}")
        time.sleep(0.5)

def run_credential_hunting(session):
    print("Running Credential Hunting (Deep)...")
    session.post(f"{TARGET}/", data={"username": "hacker", "password": "hax"})
    session.get(f"{TARGET}/wiki/post-mortem")
    session.get(f"{TARGET}/static/.env.staging") # The payload download!
    time.sleep(0.2)

def run_fingerprinting(session):
    print("Running Honeypot Fingerprinting...")
    session.get(f"{TARGET}/wiki/does-not-exist")
    session.options(f"{TARGET}/")
    session.put(f"{TARGET}/wiki/home", data="test data")

playbooks = [
    run_reconnaissance, 
    run_credential_stuffing, 
    run_curious_insider, 
    run_credential_hunting, 
    run_fingerprinting
]

print("Starting 15 simulated attacker sessions...")
for i in range(15):
    print(f"\n--- Session {i+1} ---")
    s = requests.Session()
    # Assign a random user agent to create a unique session ID in our honeypot logs
    s.headers.update({"User-Agent": f"{random.choice(USER_AGENTS)} - Run {i}"})
    
    # Pick a random playbook to execute
    playbook_to_run = random.choice(playbooks)
    playbook_to_run(s)
    
    time.sleep(1) # Short pause between sessions

print("\nAll 15 attacker sessions completed!")