import psutil
import time
import numpy as np
import sys
import os


cpu_usages = []
ram_usages = []

FOLDER_NAME = 'telemetry_results'

if not os.path.exists(FOLDER_NAME):
    os.mkdir(FOLDER_NAME)

if len(sys.argv) < 2:
    print('you forgot to mention number of clients')
    exit()

FILE_NAME = f'{FOLDER_NAME}/client_results_{sys.argv[1]}'

try:
    while True:
        cpu_usages.append(round(psutil.cpu_percent(interval=0.25), 2))

        ram = psutil.virtual_memory()
        ram_usages.append(round(ram.percent, 2))

        with open(FILE_NAME + '_cpu.csv', 'a+') as f:
            f.write(f'{cpu_usages[-1]}\n')

        with open(FILE_NAME + '_ram.csv', 'a+') as f:
            f.write(f'{ram_usages[-1]}\n')

        time.sleep(0.25)

except KeyboardInterrupt:
    print("\nCtrl+C detected! Performing action...")
    
    cpu_np = np.array(cpu_usages)
    print(f'cpu usage% mean: {np.mean(cpu_np)}     median: {np.median(cpu_np)}       max:{np.max(cpu_np)}')

    ram_np = np.array(ram_usages)
    print(f'ram usage% mean: {np.mean(ram_np)}     median: {np.median(ram_np)}       max:{np.max(ram_np)}')

    # with open(FILE_NAME + '_cpu.csv', 'w') as f:
    #     f.write('\n'.join(list(map(str,cpu_usages))))

    # with open(FILE_NAME + '_ram.csv', 'w') as f:
    #     f.write('\n'.join(list(map(str,ram_usages))))

finally:
    print("Exiting the program.")
