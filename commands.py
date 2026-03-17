from filesystem import list_files, create_file, read_file, delete_file
from history import show_history
import os
import subprocess
import datetime
import pytz
import platform
import difflib
import threading
import time

aliases = {}

COMMAND_LIST = [
"help","list","create","read","delete","cd","pwd",
"history","sys","clear","uptime",
"date","time","worldtime",
"add","sub","mul","div","calc",
"alias","run","sleep"
]


def execute_command(command, args):

    if command in aliases:
        command = aliases[command]

    if command == "help":
        print("""
AVAILABLE COMMANDS

File Operations
list [path]
create <path>
read <path>
delete <path>

Directory
cd <folder>
pwd

System
history
sys <command>
clear
uptime

Date & Time
date
time
worldtime <country>

Calculator
add a b
sub a b
mul a b
div a b
calc <expression>

Advanced
alias <short> <command>
run <script.txt>
sleep <seconds>

exit
""")

    elif command == "list":
        if args:
            list_files(args[0])
        else:
            list_files()

    elif command == "create":
        if args:
            create_file(args[0])
        else:
            print("Path required")

    elif command == "read":
        if args:
            read_file(args[0])
        else:
            print("Path required")

    elif command == "delete":
        if args:
            delete_file(args[0])
        else:
            print("Path required")

    elif command == "cd":
        if args:
            try:
                os.chdir(args[0])
            except:
                print("Directory not found")

    elif command == "pwd":
        print(os.getcwd())

    elif command == "history":
        show_history()

    elif command == "sys":
        if args:
            try:
                output = subprocess.getoutput(" ".join(args))
                if output:
                    print(output)
            except Exception as e:
                print(f"Error executing system command: {e}")

    elif command == "clear":
        return "CLEAR"

    elif command == "uptime":
        print("System:", platform.system(), platform.release())
        print("Current time:", datetime.datetime.now())

    elif command == "date":
        print(datetime.date.today())

    elif command == "time":
        print(datetime.datetime.now().strftime("%H:%M:%S"))

    elif command == "worldtime":

        zones = {
            "india":"Asia/Kolkata",
            "usa":"America/New_York",
            "uk":"Europe/London",
            "japan":"Asia/Tokyo",
            "australia":"Australia/Sydney"
        }

        if args and args[0].lower() in zones:
            tz = pytz.timezone(zones[args[0].lower()])
            print(datetime.datetime.now(tz).strftime("%H:%M:%S"))
        else:
            print("Supported: india usa uk japan australia")

    elif command == "add":
        print(int(args[0]) + int(args[1]))

    elif command == "sub":
        print(int(args[0]) - int(args[1]))

    elif command == "mul":
        print(int(args[0]) * int(args[1]))

    elif command == "div":
        try:
            print(int(args[0]) / int(args[1]))
        except:
            print("Division error")

    elif command == "calc":
        try:
            print(eval(" ".join(args)))
        except:
            print("Invalid expression")

    elif command == "alias":
        if len(args) == 2:
            aliases[args[0]] = args[1]
            print("Alias created")

    elif command == "run":
        if args:
            try:
                with open("scripts/" + args[0]) as file:
                    for line in file:
                        parts = line.strip().split()
                        if parts:
                            execute_command(parts[0], parts[1:])
            except:
                print("Script not found")

    elif command == "sleep":
        if args:
            sec = int(args[0])

            def task():
                time.sleep(sec)
                print("Background task finished")

            thread = threading.Thread(target=task)
            thread.start()

    else:
        suggestion = difflib.get_close_matches(command, COMMAND_LIST, n=1)

        if suggestion:
            print("Unknown command. Did you mean:", suggestion[0])
        else:
            print("Unknown command")