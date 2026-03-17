import os
from commands import execute_command
from history import add_history
from config import load_config

GREEN = "\033[92m"
RESET = "\033[0m"

config = load_config()

print(GREEN + "MiniCLI Started" + RESET)
print("Type 'help' to see commands")

while True:

    prompt = GREEN + f"[MiniCLI {os.getcwd()}] > " + RESET
    user_input = input(prompt).strip()

    if not user_input:
        continue

    add_history(user_input)

    parts = user_input.split()
    command = parts[0].lower()
    args = parts[1:]

    if command == "exit":
        print("Exiting MiniCLI...")
        break

    execute_command(command, args)