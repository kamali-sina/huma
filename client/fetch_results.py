import requests
import os
import sys
from time import sleep

FOLDER_NAME = 'preparation_results'
DW_ADDRESS = os.getenv("DW_ADDRESS", "http://24.199.102.212:8000")

if not os.path.exists(FOLDER_NAME):
    os.mkdir(FOLDER_NAME)

if len(sys.argv) < 4:
    print('you forgot to mention number of clients')
    # number start total
    exit()

if sys.argv[1] == sys.argv[3]:
    FILE_NAME = f'{FOLDER_NAME}/client_times_{sys.argv[3]}.csv'
else:
    FILE_NAME = f'{FOLDER_NAME}/client_times_{sys.argv[3]}_from_{sys.argv[2]}.csv'


data = {
    'clients': int(sys.argv[1]),
    'start_from': int(sys.argv[2])
}

sleep(5)
response = requests.get(DW_ADDRESS + "/uploads/get_results", data=data)

while response.status_code != 200:
    sleep(5)
    response = requests.get(DW_ADDRESS + "/uploads/get_results", data=data)

with open(FILE_NAME, 'w') as f:
    results = response.json()['reponse_times']
    f.write('\n'.join(list(map(str,results))))
