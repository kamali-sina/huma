import requests
import os
import sys

DW_ADDRESS = os.getenv("DW_ADDRESS", "http://24.199.102.212:8000")

data = {
    'clients': int(sys.argv[1])
}

response = requests.get(DW_ADDRESS + "/uploads/set_clients", data=data)
print(f'set clients: {response.status_code}')
