import subprocess

def run():
    print("Stopping Formbricks local environment...")
    try:
        subprocess.run(["docker","compose", "down", "-v"], check=True)
        print(" Resources cleaned up.")
    except subprocess.CalledProcessError as e:
        print(f" Error stopping Docker: {e}")
