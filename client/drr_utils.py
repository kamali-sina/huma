import os
import requests
from time import sleep

FAKE_LEAF_IDENTIFIER = "fl_"
DATA_SIZE_PAD_LENGTH = 8
SEQUENCE_NUMBER_LENGTH = 4


def __int_to_bytes(x: int) -> bytes:
    return x.to_bytes((x.bit_length() + 7) // 8, "big")


def __int_from_bytes(xbytes: bytes) -> int:
    return int.from_bytes(xbytes, "big")


def __pad_bytes_to_length(b: bytes, length) -> bytes:
    assert len(b) <= length, f"trying to pad a value longer than {length}"
    pad = length - len(b)
    b2 = b"\x00" * pad + b
    return b2


def unpad(chunks: list[bytes]) -> bytes:
    if not chunks:
        return b""

    last_chunk = chunks[-1]
    if len(last_chunk) < 3:
        raise ValueError("Last chunk too small to contain padding length")

    pad_len = int.from_bytes(last_chunk[-3:], "big")

    if pad_len + 3 > len(last_chunk):
        raise ValueError("Invalid padding length")

    chunks[-1] = last_chunk[: -(pad_len + 3)]
    return b"".join(chunks)


def recover_data(base_path, fake_leafs, filename="reconstructed_file.pdf"):
    sequence_dict = {}
    data_remainder_size = -1
    sequence_numbers = []

    for leaf in fake_leafs:
        with open(os.path.join(base_path, leaf), "rb") as f:
            sequence_number = __int_from_bytes(f.read(SEQUENCE_NUMBER_LENGTH))
            if sequence_number == 0:
                data_remainder_size = __int_from_bytes(f.read(DATA_SIZE_PAD_LENGTH))
            sequence_dict[sequence_number] = leaf
            sequence_numbers.append(sequence_number)

    print("total size to read: ", data_remainder_size)
    reconstructed_file = b""

    for i in sorted(sequence_numbers):
        leaf = sequence_dict[i]
        with open(os.path.join(base_path, leaf), "rb") as f:
            print("leaf: " + leaf)
            padding_size = SEQUENCE_NUMBER_LENGTH
            f.read(SEQUENCE_NUMBER_LENGTH)
            if i == 0:
                f.read(DATA_SIZE_PAD_LENGTH)
                padding_size += DATA_SIZE_PAD_LENGTH

            data = f.read()
            if len(data) > data_remainder_size:
                data = data[:data_remainder_size]
            reconstructed_file += data
            data_remainder_size -= len(data)
            print(list(data[:10]))
            print("full size of file: ", len(data) + padding_size)
            print("full size read data: ", len(data))

    print("len of constructed file: ", len(reconstructed_file))

    return reconstructed_file


def save_images_to_folder(base_path, images, folder_name):
    try:
        os.mkdir(folder_name)
    except:
        pass
    download_images(base_path, images, folder_name)


def download_images(base_path, images, folder_name):
    count = 0
    # print(f"Total {len(images)} Image Found!")
    if len(images) != 0:
        for i, image in enumerate(images):
            try:
                image_link = image["data-srcset"]
            except:
                try:
                    image_link = image["data-src"]
                except:
                    try:
                        image_link = image["data-fallback-src"]
                    except:
                        try:
                            image_link = image["src"]
                        except:
                            pass
            success = False
            while not success:
                try:
                    r = requests.get(base_path + image_link).content
                    # print(r)
                    with open(f"{folder_name}/{os.path.basename(image_link)}", "wb+") as f:
                        f.write(r)

                    count += 1
                    success = True
                except Exception as e:
                    sleep(0.5)

        # if count == len(images):
        #     print("All Images Downloaded!")
        # else:
        #     print(f"Total {count} Images Downloaded Out of {len(images)}")
