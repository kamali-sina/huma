import sys
import numpy as np
import os

FOLDER_NAME = 'client_results'

if not os.path.exists(FOLDER_NAME):
    os.mkdir(FOLDER_NAME)

if len(sys.argv) < 2:
    print('you forgot to mention number of clients')
    exit()

FILE_NAME = f'{FOLDER_NAME}/client_times_{sys.argv[1]}.csv'

if len(sys.argv) == 3:
    if sys.argv[2] != '1':
        FILE_NAME = f'{FOLDER_NAME}/client_times_{sys.argv[1]}_from_{sys.argv[2]}.csv'

number_of_clients = int(sys.argv[1])
starting_from = 1
if len(sys.argv) == 3:
    starting_from = int(sys.argv[2])
times = []

with open(FILE_NAME, 'w') as wf:
    for i in range(starting_from, number_of_clients + starting_from):
        file_name = f'client_times/c_{i}.txt'

        with open(file_name, 'r') as f:
            wf.write(f.read())
            wf.write('\n')

# times_np = np.array(times)

# print(f'times mean: {np.mean(times_np)}     median: {np.median(times_np)}     max:{np.max(times_np)}')

# with open('client_times.csv', 'a') as f:
#     f.write(f'{number_of_clients},{np.mean(times_np)},{np.min(times_np)},{np.percentile(times_np, 25)},{np.median(times_np)},{np.percentile(times_np, 75)},{np.max(times_np)}\n')