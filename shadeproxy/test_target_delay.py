import requests
from time import time
import numpy as np
target = 'http://159.203.11.161/smallpage'

times = []

for i in range(100):
    start = time()
    response = requests.get(target)
    times.append(time() - start)

print(np.mean(times))
print(np.std(times))