history_list = []

def add_history(cmd):
    history_list.append(cmd)

def show_history():
    for i,cmd in enumerate(history_list,1):
        print(i,cmd)