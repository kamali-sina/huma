import requests
from time import time

txt = "s" * 370
total_times = []
for i in range(1000):
    start_time = time()
    r = requests.post("http://127.0.0.1:8000/", data={"text": txt})
    total_time = time() - start_time
    total_times.append(total_time)

with open("huma_benign_client_side_results.csv", "w") as f:
    for t in total_times:
        f.write(str(t) + "\n")
