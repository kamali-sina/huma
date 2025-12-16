import requests
import base64
from time import sleep


def pad_and_chunk(data: bytes, chunk_size: int) -> list[bytes]:
    if chunk_size <= 3:
        raise ValueError("Chunk size must be greater than 3 to support padding")

    chunks = []
    for i in range(0, len(data), chunk_size):
        chunks.append(data[i : i + chunk_size])

    last_chunk = chunks[-1] if chunks else b""
    remainder = len(last_chunk)
    if remainder < chunk_size:
        pad_len = chunk_size - remainder - 3  # leave room for 3-byte length
        if pad_len < 0:
            # not enough room, push to next chunk
            pad_len = chunk_size - 3
            chunks[-1] = last_chunk[: chunk_size - 3]
        pad = b"\x00" * pad_len + pad_len.to_bytes(3, "big")
        chunks[-1] += pad
    elif remainder == chunk_size:
        # add a full new chunk with just padding
        pad_len = chunk_size - 3
        pad_chunk = b"\x00" * pad_len + pad_len.to_bytes(3, "big")
        chunks.append(pad_chunk)

    return chunks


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


def submit_chunks_to_dw(chunks, dw_address, user_id, user_uuid):
    b64_chunks = []
    for chunk in chunks:
        b64_chunks.append(base64.b64encode(chunk))

    data = {}

    data["user_id"] = user_id
    data["payload"] = b64_chunks
    data["num"] = 1
    data["total"] = len(chunks)
    data["user_uuid"] = user_uuid

    success = False
    while not success:
        try:
            requests.post(dw_address + "/uploads/writedbalt", data=data)
            success = True
        except Exception as e:
            print(e)
            sleep(0.2)
    # print(f'wrote {total_size} to dw')
