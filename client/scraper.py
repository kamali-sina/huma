import os
import shutil
import requests
from bs4 import BeautifulSoup
import atexit
import psutil
import subprocess
import socket
import json
import dpkt
from time import sleep
import pandas as pd
from settings import *
import drr_utils
from tqdm import tqdm


def kill_process_and_children(pid: int, sig: int = 15):
    try:
        proc = psutil.Process(pid)
    except psutil.NoSuchProcess as e:
        return

    for child_process in proc.children(recursive=True):
        child_process.send_signal(sig)

    proc.send_signal(sig)


class Scraper:
    def __init__(
        self, requester, cookies, request_address, dry_run=False, save_pcaps=False
    ) -> None:
        self.dry_run = dry_run
        self.save_pcaps = save_pcaps
        self.requester = requester
        self.cookies = cookies
        self.request_address = request_address

        self._init_directories()

    def run(self, run_id=0, request_count=100) -> None:
        print(f"starting {self.requester}_run_{run_id}, as the {self.requester}")
        run_directory = os.path.join(
            SCRAPE_RESULT_PATH, f"{self.requester}_run_{run_id}"
        )
        if not self.dry_run:
            self._create_fresh_dir(run_directory)

        for i in tqdm(range(request_count)):
            while not self.request_and_record(run_directory, run_id, i):
                continue

    def request_and_record(self, run_directory, run_id, request_number) -> bool:
        request_name = f"{self.requester}_request_{run_id}_{request_number}"
        dump_file = os.path.join(TEMP_DUMP_PATH, request_name) + TCPDUMP_FILE_EXT
        tcpdump_process = self._start_tcpdump(dump_file)
        sleep(0.2)

        self._full_fetch_website()

        kill_process_and_children(tcpdump_process.pid)

        was_successful = True
        trace_data = self._collect_traces(dump_file)
        save_file = os.path.join(run_directory, request_name) + CSV_FILE_EXT

        try:
            if not self.dry_run:
                self._save_trace_data(save_file, trace_data)
        except Exception as e:
            print(f"error {e}, retrying...")
            return False

        try:
            if not self.save_pcaps:
                os.remove(dump_file)
        except:
            was_successful = False

        return was_successful

    def _full_fetch_website(self, eval=True):
        response = requests.get(self.request_address, cookies=self.cookies)
        if not eval:
            print(response.text)
        soup = BeautifulSoup(response.text, "html.parser")
        images = soup.findAll("img")
        drr_utils.save_images_to_folder(self.request_address, images, IMAGES_FOLDER)

    def _save_trace_data(self, save_file, trace_data) -> None:
        with open(save_file, "w") as f:
            f.write("time,size\n")
            for time, size in trace_data:
                f.write(f"{time},{size}\n")

    def _init_directories(self) -> None:
        self._create_if_not_exists(SCRAPE_OUTPUT_DIRECTORY)
        self._create_if_not_exists(SCRAPE_RESULT_PATH)
        self._create_if_not_exists(TEMP_DUMP_PATH)

    def _create_fresh_dir(self, path):
        if not os.path.exists(path):
            os.mkdir(path)
        else:
            shutil.rmtree(path)
            os.mkdir(path)

    def _create_if_not_exists(self, path):
        if not os.path.exists(path):
            os.mkdir(path)

    def _start_tcpdump(self, dump_file):
        command = f"tcpdump -n -i {NETWORK_DEVICE_NAME} -w {dump_file}"
        process = subprocess.Popen(command, shell=True)

        kill_it = lambda: kill_process_and_children(process.pid)
        atexit.register(kill_it)
        return process

    def _get_two_highst_keys(self, dictionary: dict) -> list:
        v = list(dictionary.values())
        k = list(dictionary.keys())
        value1_index = v.index(max(v))
        key1 = k[value1_index]
        k.pop(value1_index)
        v.pop(value1_index)
        key2 = k[v.index(max(v))]
        return [key1, key2]

    def _inet_to_str(self, inet) -> str:
        try:
            return socket.inet_ntop(socket.AF_INET, inet)
        except:
            return socket.inet_ntop(socket.AF_INET6, inet)  # IPv6

    def _collect_traces(self, dump_file) -> list:
        with open(dump_file, "rb") as f:
            pcap = dpkt.pcap.Reader(f)

            packets = []
            ips = {}
            i = 0

            for ts, pkt in pcap:
                eth = dpkt.ethernet.Ethernet(pkt)
                ip = eth.data

                packet = {
                    "src": self._inet_to_str(ip.src) if hasattr(ip, "src") else None,
                    "dst": self._inet_to_str(ip.dst) if hasattr(ip, "dst") else None,
                    "ts": ts,
                    "size": len(eth),
                }
                ips[packet["src"]] = ips.get(packet["src"], 0) + 1
                packets.append(packet)

            all_packets = pd.DataFrame.from_dict(packets)
            highest_repeating_ips = self._get_two_highst_keys(ips)
            traffic = all_packets.loc[all_packets["src"].isin(highest_repeating_ips)]

            base_ts = traffic["ts"].iloc[0]
            local_ip = traffic["src"].iloc[0]
            trace_data = []
            for _, row in traffic.iterrows():
                seconds = row["ts"] - base_ts
                inbound = 1 if row["src"] == local_ip else -1
                trace_data.append((seconds, inbound * row["size"]))

        return trace_data
