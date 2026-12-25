"""Run a Python file inside the open Unreal editor and print its log. Usage: ue.py script.py"""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import remote_execution as r
def run(code, wait=20):
    x = r.RemoteExecution(); x.start(); t = time.time()
    try:
        while not x.remote_nodes:
            if time.time()-t > wait: raise SystemExit("no Unreal editor answered")
            time.sleep(.2)
        x.open_command_connection(x.remote_nodes[0]["node_id"])
        return x.run_command(code, unattended=True, exec_mode=r.MODE_EXEC_FILE)
    finally: x.stop()
if __name__ == "__main__":
    o = run(open(sys.argv[1], encoding="utf8").read())
    for l in o["output"]: print(l["output"].rstrip())
    print("SUCCESS" if o["success"] else "FAILED " + str(o["result"]))
