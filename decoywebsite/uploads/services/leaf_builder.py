import os
import requests
from bs4 import BeautifulSoup

FAKE_LEAF_IDENTIFIER = "fl_"
FAKE_LEAF_VAL_LENGTH = 3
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


def __create_fake_name(actual_name: str, template_number: int, user_id:str) -> str:
    # TODO: Add support for file paths like: "temp/tem2/something.png"
    head, tail = os.path.split(actual_name)
    assert len(FAKE_LEAF_IDENTIFIER) + FAKE_LEAF_VAL_LENGTH + len(user_id) < len(
        tail
    ), f"filename is too small: {tail}"
    new_tail = (
        FAKE_LEAF_IDENTIFIER
        + f"{str(template_number):0>3}"
        + user_id
        + tail[len(FAKE_LEAF_IDENTIFIER) + FAKE_LEAF_VAL_LENGTH + len(user_id) :]
    )
    return os.path.join(head, new_tail)


def get_data_to_write_length(leaf_count, leaf_total_size, data_to_be_written_length):
    if (
        data_to_be_written_length
        + DATA_SIZE_PAD_LENGTH
        + leaf_count * SEQUENCE_NUMBER_LENGTH
        <= leaf_total_size
    ):
        return data_to_be_written_length
    return leaf_total_size - DATA_SIZE_PAD_LENGTH - leaf_count * SEQUENCE_NUMBER_LENGTH


def get_total_number_of_templates(
    leaf_count, leaf_total_size, data_to_be_written_length
):
    i = 0
    remaining_size = data_to_be_written_length
    while remaining_size > 0:
        write_len = get_data_to_write_length(
            leaf_count, leaf_total_size, remaining_size
        )
        remaining_size -= write_len
        i += 1
    return i


def write_to_files(file_paths: list, file_names: list, data_to_be_written: bytes, template_number, user_id):
    file_sizes = []
    for path in file_paths:
        file_sizes.append(os.path.getsize(path))

    # print(f'sum of file sizes: {sum(file_sizes)}')

    assert len(data_to_be_written) + DATA_SIZE_PAD_LENGTH + len(
        file_names
    ) * SEQUENCE_NUMBER_LENGTH <= sum(
        file_sizes
    ), f"data to be written is too large. Consider chunking the data. {len(data_to_be_written)}, {sum(file_sizes)}"

    fake_leafs = []
    size_remainder = len(data_to_be_written)
    i = 0
    while size_remainder > 0:
        file_name = file_names[i]
        file_path = file_paths[i]
        file_size = file_sizes[i]
        fake_leaf_file_path = __create_fake_name(file_path, template_number, user_id)
        fake_leaf_file_name = __create_fake_name(file_name, template_number, user_id)

        paddings = SEQUENCE_NUMBER_LENGTH
        if i == 0:
            # first packet, we should add length information
            paddings += DATA_SIZE_PAD_LENGTH
        size_to_write = min(size_remainder, file_size - paddings)

        with open(os.path.join(fake_leaf_file_path), "wb+") as f:
            # Adding sequence number
            sequence_number_bytes = __pad_bytes_to_length(
                __int_to_bytes(i), SEQUENCE_NUMBER_LENGTH
            )
            f.write(sequence_number_bytes)

            # Adding total length to the first file
            if i == 0:
                data_size_bytes = __pad_bytes_to_length(
                    __int_to_bytes(len(data_to_be_written)), DATA_SIZE_PAD_LENGTH
                )
                f.write(data_size_bytes)

            if size_remainder == size_to_write:
                f.write(data_to_be_written[-size_remainder:])
            else:
                f.write(
                    data_to_be_written[
                        -size_remainder : -size_remainder + size_to_write
                    ]
                )
            # print('wrote: ', size_to_write)
            # print(f'from {-size_remainder} to {-size_remainder + size_to_write}')
            if size_to_write == size_remainder and size_to_write < file_size:
                # Pad the file to the desired size
                filler_data = b"\x00" * (file_size - size_to_write - paddings)
                # print("writing filler data of length", len(filler_data))
                # print("total written size: ", len(filler_data) + size_to_write)
                f.write(filler_data)

        size_remainder -= size_to_write
        fake_leafs.append(fake_leaf_file_name)
        i += 1

        # TODO: if done with writing the data to files, keep the rest of the files untouched
    return fake_leafs


def recover_data(base_path, fake_leafs, filename="reconstructed_file.pdf"):
    sequence_dict = {}
    data_remainder_size = -1

    for leaf in fake_leafs:
        with open(os.path.join(base_path, leaf), "rb") as f:
            sequence_number = __int_from_bytes(f.read(SEQUENCE_NUMBER_LENGTH))
            if sequence_number == 0:
                data_remainder_size = __int_from_bytes(f.read(DATA_SIZE_PAD_LENGTH))
            sequence_dict[sequence_number] = leaf

    # print('total size to read: ', data_remainder_size)
    reconstructed_file = b""

    for i in range(len(fake_leafs)):
        leaf = sequence_dict[i]
        with open(os.path.join(base_path, leaf), "rb") as f:
            # print('leaf: ' + leaf)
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
            # print(list(data[:10]))
            # print('full size of file: ', len(data) + padding_size)
            # print('full size read data: ', len(data))

    # TODO: choose to either save to file or return. Both seems a bit wasteful!
    print("len of constructed file: ", len(reconstructed_file))
    with open(filename, "wb+") as f:
        f.write(reconstructed_file)

    return reconstructed_file


def test_huma_client_receive():
    base_url = "http://127.0.0.1:8000/"
    response = requests.request(method="get", url=base_url, data={"X-Humz": "sinz"})
    assert response.status_code == 200, "ERROR: webpage not loading"
    soup = BeautifulSoup(response.content, "html.parser")

    files = []

    for data in soup(["img"]):
        leaf_name = data.attrs["src"]
        _, tail = os.path.split(leaf_name)
        if tail.startswith(FAKE_LEAF_IDENTIFIER):
            files.append(leaf_name)

    for leaf in files:
        response = requests.request(
            method="get", url=base_url[:-1] + leaf, data={"X-Humz": "sinz"}
        )
        # print(response.content.decode())


if __name__ == "__main__":
    test_huma_client_receive()
