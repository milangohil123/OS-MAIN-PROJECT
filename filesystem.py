import os


def list_files(path="."):
    try:
        for f in os.listdir(path):
            print(f)
    except Exception as e:
        print("Error:", e)


def create_file(path):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
        open(path,"w").close()
        print("File created:",path)
    except Exception as e:
        print("Error creating file:",e)


def read_file(path):
    try:
        with open(path) as f:
            print(f.read())
    except Exception as e:
        print("Error:",e)


def delete_file(path):
    try:
        os.remove(path)
        print("File deleted:",path)
    except Exception as e:
        print("Error:",e)