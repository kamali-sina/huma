from fabric import Connection, ThreadingGroup
import time
import requests
import os
import threading
import sys
from tqdm import tqdm

# Configuration ---------------------------------------------

from settings import *

# No need to change -----------------------------------------

DW_ADDRESS = os.getenv("DW_ADDRESS", "http://24.199.102.212:8000")
REMOTE_VENV_DW = "huma/venv/bin/activate"
REMOTE_VENV_SP = "nHuma/venv/bin/activate"
REMOTE_VENV_CLI = "huma/venv/bin/activate"
DW_RUN_SCRIPT = "python3 manage.py runserver 0.0.0.0:8000"
SP_RUN_SCRIPT = "python3 shadeproxy.py"
TELEMETRY_SCRIPT = "python3 huma/telemetry.py {}"
EXPERIMENT_SCRIPT = "bash run_clients.sh {} {} {}"
REMOTE_DATA_DIR = "/home/user/data"
LOCAL_DATA_DIR = "./collected_data"
STORAGE_FOLDER = 'temp_storage'

# -----------------------------------------------------------

def start_dw(conn):
    cmd = (
        f"nohup bash -lc 'source {REMOTE_VENV_DW} && cd huma/decoywebsite && make reset && {DW_RUN_SCRIPT}' "
        f"> server.log 2>&1 &"
    )
    return conn.run(cmd, pty=False)

def start_sp(conn):
    cmd = (
        f"nohup bash -lc 'source {REMOTE_VENV_SP} && cd huma/shadeproxy && {SP_RUN_SCRIPT}' "
        f"> server.log 2>&1 &"
    )
    return conn.run(cmd, pty=False)

def start_telemetry_dw(conn, total_times):
    cmd = (
        f"nohup bash -lc 'source {REMOTE_VENV_DW} && {TELEMETRY_SCRIPT.format(total_times)}' "
        f"> telemetry.log 2>&1 & echo $! > telemetry.pid"
    )
    return conn.run(cmd, pty=False)

def start_telemetry_sp(conn, total_times):
    cmd = (
        f"nohup bash -lc 'source {REMOTE_VENV_SP} && {TELEMETRY_SCRIPT.format(total_times)}' "
        f"> telemetry.log 2>&1 & echo $! > telemetry.pid"
    )
    return conn.run(cmd, pty=False)

def stop_telemetry(conn):
    conn.run("kill $(cat telemetry.pid)", warn=True)

def stop_dw(conn):
    conn.run("fuser -k 8000/tcp", warn=True)

def stop_sp(conn):
    conn.run("fuser -k 8001/tcp", warn=True)

def run_experiment(conn, total_times, number_here, start_from):
    cmd = f"ulimit -n 2048 && bash -lc 'source {REMOTE_VENV_CLI} && cd huma/client && {EXPERIMENT_SCRIPT.format(total_times, number_here, start_from)}'"
    conn.run(cmd, pty=True)

def fetch_data(conn, target_dir):
    conn.get(REMOTE_DATA_DIR, local=target_dir)

def cleanup():
    os.system('rm -rf preparation_results preparation_results.zip decoy_results decoy_results.zip shade_results shade_results.zip')

    dw_c = Connection(DECOY_WEBSITE_MACHINE)
    sp_c = Connection(SHADE_PROXY_MACHINE)

    print("Running quick cleanup…")
    dw_c.run('rm -rf telemetry_results decoy_results preparation_results shade_results')
    sp_c.run('rm -rf telemetry_results decoy_results preparation_results shade_results')

def clean_multi_run():
    os.system(f'rm -rf {STORAGE_FOLDER}')

def run_for_clients(total_times):
    client_c = Connection(CLIENT_MACHINE_1)
    if total_times > 128:
        client_c2 = Connection(CLIENT_MACHINE_2)
    dw_c = Connection(DECOY_WEBSITE_MACHINE)
    sp_c = Connection(SHADE_PROXY_MACHINE)

    print("Starting servers on sp and dw…")
    start_dw(dw_c)
    start_sp(sp_c)

    time.sleep(3)

    print("Starting telemetry on dw and sp")
    start_telemetry_dw(dw_c, total_times)
    start_telemetry_sp(sp_c, total_times)

    time.sleep(1.5)

    print("Running experiment on clients…")
    if total_times > 128:
        t1 = threading.Thread(target=run_experiment, args=(client_c, total_times, total_times//2, 0))
        t2 = threading.Thread(target=run_experiment, args=(client_c2, total_times, total_times//2, total_times//2))
        t1.start()
        t2.start()

        t1.join()
        t2.join()
    else:
        run_experiment(client_c, total_times, total_times, 0)



    print('waiting for final results')
    time.sleep(10)
    response = requests.get(DW_ADDRESS + "/uploads/is_done")
    print(response.status_code)
    while response.status_code != 200:
        time.sleep(5)
        response = requests.get(DW_ADDRESS + "/uploads/is_done")
        print(response.status_code)

    stop_dw(dw_c)
    stop_sp(sp_c)

    print("Done.")

def fetch_full_data():
    dw_c = Connection(DECOY_WEBSITE_MACHINE)
    sp_c = Connection(SHADE_PROXY_MACHINE)
    print("Fetching data…")
    dw_c.run('mv telemetry_results decoy_results')
    dw_c.run('zip -r decoy_results.zip decoy_results')
    dw_c.get('decoy_results.zip', local='decoy_results.zip')

    dw_c.run('zip -r preparation_results.zip preparation_results')
    dw_c.get('preparation_results.zip', local='preparation_results.zip')

    sp_c.run('mv telemetry_results shade_results')
    sp_c.run('zip -r shade_results.zip shade_results')
    sp_c.get('shade_results.zip', local='shade_results.zip')

    print('fetched all')


def run_scalability_test_and_fetch():
    tests = [1,2,4,8,16,32,64,128,256]

    cleanup()

    for clients in tests:
        print(f'running for {clients} clients')
        run_for_clients(clients)

    fetch_full_data()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            runs = int(sys.argv[1])
        except:
            print('Error: argument should be an integer')
            exit()

        print(f'running for {runs} times')
        clean_multi_run()
        os.system(f'mkdir {STORAGE_FOLDER}')

        for run in tqdm(range(runs)):
            run_scalability_test_and_fetch()
            # os.system(f'mv decoy_results.zip {STORAGE_FOLDER}/decoy_results_{run}.zip')
            # os.system(f'mv preparation_results.zip {STORAGE_FOLDER}/preparation_results_{run}.zip')
            # os.system(f'mv shade_results.zip {STORAGE_FOLDER}/shade_results_{run}.zip')
            os.system(f'unzip decoy_results.zip -d {STORAGE_FOLDER}/run_{run}/')
            os.system(f'unzip preparation_results.zip -d {STORAGE_FOLDER}/run_{run}/')
            os.system(f'unzip shade_results.zip -d {STORAGE_FOLDER}/run_{run}/')
        
        os.system('python3 plot_stress_onefile_multi.py')

        
    else:
        print('no specifications given')

        runs = 5
        print(f'running for {runs} times')
        clean_multi_run()
        os.system(f'mkdir {STORAGE_FOLDER}')

        for run in tqdm(range(runs)):
            run_scalability_test_and_fetch()
            # os.system(f'mv decoy_results.zip {STORAGE_FOLDER}/decoy_results_{run}.zip')
            # os.system(f'mv preparation_results.zip {STORAGE_FOLDER}/preparation_results_{run}.zip')
            # os.system(f'mv shade_results.zip {STORAGE_FOLDER}/shade_results_{run}.zip')
            os.system(f'unzip decoy_results.zip -d {STORAGE_FOLDER}/run_{run}/')
            os.system(f'unzip preparation_results.zip -d {STORAGE_FOLDER}/run_{run}/')
            os.system(f'unzip shade_results.zip -d {STORAGE_FOLDER}/run_{run}/')
        
        os.system('python3 plot_stress_onefile_multi.py')
