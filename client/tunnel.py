import requests
import os
import crypto_handler
import base64
import shutil
from time import sleep, time
from bs4 import *
import uuid
import drr_utils


def request_webpage_from_dw(
    request_page,
    user_id,
    private_key,
    aes_cipher: crypto_handler.AESCipher,
    dw_address,
    eval=False,
):
    data = {}
    data["X-Humz"] = user_id
    msg = aes_cipher.encrypt(request_page)
    data["X-Reqz"] = msg
    signature = base64.b64encode(crypto_handler.sign(msg, private_key))
    data["X-Sigz"] = signature

    if not eval:
        print(len(user_id))
        print(user_id)
        print(len(msg))
        print(msg)
        print(len(signature))
        print(signature)

    data["text"] = "doolz"

    if not eval:
        print(len(user_id) + len(msg) + len(signature))
    
    success = False
    while not success:
        try:
            response = requests.post(dw_address + "/uploads/post", data=data)
            success = True
        except:
            sleep(0.3)
    # response = requests.post('https://cnn.com')
    # exit(0)
    cookies = response.cookies
    if not eval:
        print(response.status_code)
    return cookies


def perform_drr(
    user_id,
    cookies,
    dw_address,
    images_folder,
    reconstructed_byte_file_name,
    reconstructed_html_file_name,
    private_key,
    cipher: crypto_handler.AESCipher,
    eval=False,
):
    data = {}
    data["X-Humz"] = user_id

    # TODO: we might have to add random stuff to this
    msg = "fetching"
    data["X-Reqz"] = msg

    signature = base64.b64encode(crypto_handler.sign(msg.encode(), private_key))
    data["X-Sigz"] = signature

    data["text"] = "doolz"

    # if not eval:
    #     print(user_id)
    #     print(msg)
    #     print(signature)
    #     print(len(user_id) + len(msg) + len(signature))

    response = requests.post(dw_address + "/uploads/post", data=data, cookies=cookies)

    sleep(0.1)

    response = requests.get(dw_address, cookies=cookies)
    if not eval:
        print(response.text)
    soup = BeautifulSoup(response.text, "html.parser")
    images = soup.findAll("img")

    is_there_fake_file = False
    for image in images:
        if image["src"].find(drr_utils.FAKE_LEAF_IDENTIFIER) != -1:
            is_there_fake_file = True
            break

    if not is_there_fake_file:
        return False

    drr_utils.save_images_to_folder(dw_address, images, images_folder)

    if not eval:
        fake_leafs = []
        fake_leafs_abs = []

        for file in os.listdir("images/"):
            if os.path.basename(file).startswith(drr_utils.FAKE_LEAF_IDENTIFIER):
                fake_leafs_abs.append(os.path.join(images_folder, file))
                fake_leafs.append(file)

        if not fake_leafs:
            print("no fake leaf existed, aborting drr...")
            return False

        reconstructed_file = drr_utils.recover_data(
            images_folder, fake_leafs, reconstructed_byte_file_name
        )
        for i in reconstructed_file[:10]:
            print(i)

        main_content = drr_utils.unpad([reconstructed_file])
        print(cipher.decrypt(main_content)[-100:])
        with open(reconstructed_html_file_name, "w+") as f:
            f.write(cipher.decrypt(main_content))

    return True


def perform_alt_drr(
    user_id,
    cookies,
    dw_address,
    images_folder,
    reconstructed_byte_file_name,
    reconstructed_html_file_name,
    private_key,
    cipher: crypto_handler.AESCipher,
    eval=False,
):
    try:
        response_text = requests.get(dw_address, cookies=cookies).text
    except:
        return False
    # if not eval:
    #     print(response_text)
    soup = BeautifulSoup(response_text, "html.parser")
    images = soup.findAll("img")

    is_there_fake_file = False
    for image in images:
        if image["src"].find(drr_utils.FAKE_LEAF_IDENTIFIER) != -1:
            is_there_fake_file = True
            break

    if not is_there_fake_file:
        return False

    drr_utils.save_images_to_folder(dw_address, images, images_folder)

    val_index = response_text.find("VAL:")
    number_of_templates = int(response_text[val_index + 4 : val_index + 4 + 3])
    if not eval:
        print(f"number of templates: {number_of_templates}")

    if not eval:
        fake_leafs = []
        fake_leafs_abs = []
        total_size = 0

        for file in os.listdir("images/"):
            if os.path.basename(file).startswith(drr_utils.FAKE_LEAF_IDENTIFIER):
                fake_leafs_abs.append(os.path.join(images_folder, file))
                fake_leafs.append(file)
                total_size += os.path.getsize(os.path.join(images_folder, file))

        if not fake_leafs:
            print("no fake leaf existed, aborting drr...")
            return False

        reconstructed_file = drr_utils.recover_data(
            images_folder, fake_leafs, reconstructed_byte_file_name
        )
        for i in reconstructed_file[:5]:
            print(i)

    if number_of_templates == 1:
        return True

    # Yeah we're in the endgame now
    for i in range(number_of_templates - 1):
        while True:
            status, reconstructed_chunk = __basic_fetch_no_val_checking(
                user_id, cookies, dw_address, images_folder, eval
            )
            if not status:
                print("Oh no")
                exit(0)
            if not eval:
                reconstructed_file += reconstructed_chunk
            break

    # NOTE: ALL RECONSTRUCTED FILES HAVE TO BE APPENDED BEFORE UN PADDING AND DECRYPTING
    if not eval:
        print(f"fetched {number_of_templates} files!!!")
        # if total_size - len(reconstructed_file) == 12:
        #     main_content = reconstructed_file
        # else:
        #     main_content = drr_utils.unpad([reconstructed_file])
        # # print(cipher.decrypt(main_content)[-50:])
        # with open(reconstructed_html_file_name, "w+") as f:
        #     f.write(cipher.decrypt(main_content))
        # print(f'wrote retrieved content in {reconstructed_html_file_name}')

    return True


def __basic_fetch_no_val_checking(
    user_id, cookies, dw_address, images_folder, eval
) -> tuple[bool, bytes]:
    response_text = requests.get(dw_address, cookies=cookies).text
    if not eval:
        print(response_text)
    soup = BeautifulSoup(response_text, "html.parser")
    images = soup.findAll("img")

    is_there_fake_file = False
    for image in images:
        if image["src"].find(drr_utils.FAKE_LEAF_IDENTIFIER) != -1:
            is_there_fake_file = True
            break

    if not is_there_fake_file:
        return False, None

    drr_utils.save_images_to_folder(dw_address, images, images_folder)

    if eval:
        return True, None

    fake_leafs = []
    fake_leafs_abs = []
    total_size = 0

    for file in os.listdir("images/"):
        if os.path.basename(file).startswith(drr_utils.FAKE_LEAF_IDENTIFIER):
            fake_leafs_abs.append(os.path.join(images_folder, file))
            fake_leafs.append(file)
            total_size += os.path.getsize(os.path.join(images_folder, file))

    if not fake_leafs:
        print("no fake leaf existed, aborting drr...")
        return False

    reconstructed_file = drr_utils.recover_data(images_folder, fake_leafs)
    for i in reconstructed_file[:5]:
        print(i)
    return True, reconstructed_file
