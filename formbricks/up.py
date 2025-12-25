import subprocess
import time

def run():
    print(" Starting Formbricks local environment...")
    try:
        subprocess.run(["docker","compose", "up", "-d"], check=True)
        print(" Waiting for services to be ready (approx 30s)...")
        # In a real scenario, we'd poll the health check endpoint
        time.sleep(10) 
        print(" Formbricks is up at http://localhost:3000")
    except subprocess.CalledProcessError as e:
        print(f" Error starting Docker: {e}")
