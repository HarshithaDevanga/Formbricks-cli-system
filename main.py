import sys
from formbricks import up, down, generate, seed

def main():
    if len(sys.argv) < 3:
        print("Usage: python main.py formbricks [up|down|generate|seed]")
        return

    command = sys.argv[2]
    
    commands = {
        "up": up.run,
        "down": down.run,
        "generate": generate.run,
        "seed": seed.run
    }
    
    if command in commands:
        commands[command]()
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()
