# from selenium import webdriver
import requests
# from selenium.webdriver.firefox.options import Options
import os
import sys
import crypto_handler
import base64
import shutil
from time import sleep, time
from bs4 import *
import uuid
import drr_utils
from tunnel import *
from settings import *
from scraper import Scraper
import numpy as np
import pickle

SIZES = ["smallpage", "medpage", "largepage"]
ACTUAL_SIZES_IN_BYTES = [1300000, 3200000, 9200000]
EVAL_TARGET = "http://159.203.11.161/{}"
RESULTS_FILE = "results_throughput.txt"
TIMES_FOLDER = "throughput_times"
DUMP_FILE = TIMES_FOLDER + "/{}_{}_{}_times.pkl"

DW_ADDRESS = os.getenv("DW_ADDRESS", "http://24.199.102.212:8000")
# DW_ADDRESS = os.getenv("DW_ADDRESS", "http://0.0.0.0:8000")


def reset():
    try:
        shutil.rmtree(IMAGES_FOLDER)
    except:
        pass
    try:
        os.remove(RECONSTRUCTED_BYTES_FILE)
    except:
        pass
    try:
        os.remove(RECONSTRUCTED_HTML_FILE)
    except:
        pass


def test_reconstruct(cipher):
    fake_leafs_abs = []
    fake_leafs = []
    for file in os.listdir("images/"):
        if os.path.basename(file).startswith(drr_utils.FAKE_LEAF_IDENTIFIER):
            fake_leafs_abs.append(os.path.join(IMAGES_FOLDER, file))
            fake_leafs.append(file)

    if not fake_leafs:
        print("no fake leaf existed, aborting drr...")
        exit()

    reconstructed_file = drr_utils.recover_data(
        IMAGES_FOLDER, fake_leafs, RECONSTRUCTED_BYTES_FILE
    )
    for i in reconstructed_file[:10]:
        print(i)

    main_content = drr_utils.unpad([reconstructed_file])
    # print(main_content)
    print(cipher.decrypt(main_content)[-10:])
    with open(RECONSTRUCTED_HTML_FILE, "w+") as f:
        f.write(cipher.decrypt(main_content))


def run_huma_client_throughput_test(
    target, dw_state, target_index, request_count=100, eval=True
):
    reset()
    target_size = ACTUAL_SIZES_IN_BYTES[target_index]

    with open("UserPrivKey.PEM", "rb") as f:
        contents = f.read()
    private_key = crypto_handler.importKey(contents)

    with open("symkey.pem", "rb") as f:
        key = f.read()

    cipher = crypto_handler.AESCipher(key)
    user_id = "123"

    total_time = 0
    time_per_request = []

    for i in range(request_count):
        start_time = time()
        cookies = request_webpage_from_dw(
            target, user_id, private_key, cipher, DW_ADDRESS, eval=eval
        )

        # NOTE: Normal way to do it
        # sleep(5.1)
        # perform_drr(user_id, cookies, DW_ADDRESS, cipher)

        # NOTE: Quick way to do it
        while not perform_alt_drr(
            user_id,
            cookies,
            DW_ADDRESS,
            IMAGES_FOLDER,
            RECONSTRUCTED_BYTES_FILE,
            RECONSTRUCTED_HTML_FILE,
            private_key,
            cipher,
            eval=eval,
        ):
            sleep(0.1)

        single_time = time() - start_time
        total_time += single_time
        time_per_request.append(single_time)
        reset()

    np_times = np.array(time_per_request)
    mean = np.mean(np_times)
    std = np.std(np_times)
    np_throughputs = target_size / np_times
    mean_throughput = int(np.mean(np_throughputs)) + 1
    std_throughput = int(np.std(np_throughputs))

    final_message = f"requesting {target} for {request_count} times, took {total_time} for the huma client.\n"
    final_message += (
        f". requesting a single time on average took {mean}, with a std dev of {std}\n"
    )
    final_message += f". the throughput on average was {mean_throughput}Bps, with a std of {std_throughput}\n"
    print(final_message)
    with open(RESULTS_FILE, "+a") as f:
        f.write(final_message)

    dump_file_path = DUMP_FILE.format("huma", dw_state, target_index)
    with open(dump_file_path, "wb+") as f:
        pickle.dump(time_per_request, f)


def run_benign_client_throughput_test(
    target, dw_state, target_index, request_count=100
):
    total_time = 0
    time_per_request = []
    target_size = ACTUAL_SIZES_IN_BYTES[target_index]

    for _ in range(request_count):
        single_start = time()
        response = requests.get(target)
        response.content
        single_end = time()

        time_per_request.append(single_end - single_start)
        total_time += single_end - single_start

    np_times = np.array(time_per_request)
    mean = np.mean(np_times)
    std = np.std(np_times)
    np_throughputs = target_size / np_times
    mean_throughput = int(np.mean(np_throughputs)) + 1
    std_throughput = int(np.std(np_throughputs))

    final_message = f"requesting {target} for {request_count} times, took {total_time} for the benign client.\n"
    final_message += (
        f". requesting a single time on average took {mean}, with a std dev of {std}\n"
    )
    final_message += f". the throughput on average was {mean_throughput}Bps, with a std of {std_throughput}\n"
    print(final_message)
    with open(RESULTS_FILE, "+a") as f:
        f.write(final_message)

    dump_file_path = DUMP_FILE.format("benign", dw_state, target_index)
    with open(dump_file_path, "wb+") as f:
        pickle.dump(time_per_request, f)


def run_benign_client_request_test(target="", run_id=0, request_count=100):
    cookies = {}
    cookies["uuid"] = str(uuid.uuid4())

    sc = Scraper("benign", cookies, DW_ADDRESS, dry_run=False, save_pcaps=False)

    sc.run(run_id=run_id, request_count=request_count)


def run_huma_client_request_test(target, run_id=0, request_count=100):
    print("Make sure redis is not resetting...")

    reset()

    with open("UserPrivKey.PEM", "rb") as f:
        contents = f.read()
    private_key = crypto_handler.importKey(contents)

    with open("symkey.pem", "rb") as f:
        key = f.read()

    cipher = crypto_handler.AESCipher(key)
    user_id = "123"

    cookies = request_webpage_from_dw(
        target, user_id, private_key, cipher, DW_ADDRESS, eval=True
    )

    # NOTE: Normal way to do it
    # sleep(5.1)
    # perform_drr(user_id, cookies, DW_ADDRESS, cipher)

    # NOTE: Quick way to do it
    while not perform_drr(
        user_id,
        cookies,
        DW_ADDRESS,
        IMAGES_FOLDER,
        RECONSTRUCTED_BYTES_FILE,
        RECONSTRUCTED_HTML_FILE,
        private_key,
        cipher,
        eval=True,
    ):
        sleep(0.05)

    print("drr response should be set...")

    sc = Scraper("huma", cookies, DW_ADDRESS, dry_run=False, save_pcaps=False)
    sc.run(run_id=run_id, request_count=request_count)


def send_change_template_req(index_size):
    data = dict()
    data["index-size"] = index_size
    requests.post(DW_ADDRESS + "/uploads/change_template", data)
    with open(RESULTS_FILE, "+a") as f:
        f.write(f"set DW index size to {index_size}\n")


def create_if_not_exists(path):
    if not os.path.exists(path):
        os.mkdir(path)


def request_page(target='https://cnn.com', eval=False):
    with open("UserPrivKey.PEM", "rb") as f:
        contents = f.read()
    private_key = crypto_handler.importKey(contents)

    with open("symkey.pem", "rb") as f:
        key = f.read()

    cipher = crypto_handler.AESCipher(key)
    user_id = "123"

    cookies = request_webpage_from_dw(
            target, user_id, private_key, cipher, DW_ADDRESS, eval=eval
        )

    # NOTE: Quick way to do it
    while not perform_alt_drr(
        user_id,
        cookies,
        DW_ADDRESS,
        IMAGES_FOLDER,
        RECONSTRUCTED_BYTES_FILE,
        RECONSTRUCTED_HTML_FILE,
        private_key,
        cipher,
        eval=eval,
    ):
        sleep(0.1)


if __name__ == "__main__":
    reset()

    if len(sys.argv) < 2:
        print('no specific test provided. Running sample request to cnn.com..')
        request_page()
    elif sys.argv[1].strip() == 'throughput':
        create_if_not_exists(TIMES_FOLDER)
        benign_requests = [False, False, False]

        for i in range(1, 4):
            send_change_template_req(i)

            for j, size in enumerate(SIZES):
                target = EVAL_TARGET.format(size)
                print(f"target: {target}, DW size: {i}")

                run_huma_client_throughput_test(target, i, j)

                if not benign_requests[j]:
                    run_benign_client_throughput_test(target, i, j)
                    benign_requests[j] = True
    elif sys.argv[1].strip() == 'unobservability':
        EVAL_TARGET = EVAL_TARGET.format(SIZES[0])
        print(f'target: {EVAL_TARGET}')
        send_change_template_req(2)

        for i in range(4):
            run_benign_client_request_test(target=EVAL_TARGET, run_id=i, request_count=100)
            run_huma_client_request_test(target=EVAL_TARGET, run_id=i, request_count=100)
    elif sys.argv[1].strip() == 'scalability':
        if len(sys.argv) < 3:
            print('you forgot to mention client ID')
            print('usage: \n\tpython3 client.py scalability id')
            exit()

        target = 'http://159.203.11.161/smallpage'

        with open("UserPrivKey.PEM", "rb") as f:
            contents = f.read()
        private_key = crypto_handler.importKey(contents)

        with open("symkey.pem", "rb") as f:
            key = f.read()

        cipher = crypto_handler.AESCipher(key)
        user_id = f"{sys.argv[2]}"
        print(f'my user id is: {user_id}')
        start_time = time()
        cookies = request_webpage_from_dw(
                target, user_id, private_key, cipher, DW_ADDRESS, eval=eval
        )
    else:
        print('invalid option')
        print('usage: \n\tpython3 client.py <test name>\nvalid test names are: throughput, unobservability, or scalability')
        exit()
