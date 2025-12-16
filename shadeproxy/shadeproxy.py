from flask import Flask, request
from crypto_handler import AESCipher
import requests
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import base64
import uuid
import os

from utils import pad_and_chunk, submit_chunks_to_dw

CHUNK_SIZE = 2048000

DW_ADDRESS = os.getenv("DW_ADDRESS", "http://24.199.102.212:8000")
# DW_ADDRESS = os.getenv("DW_ADDRESS", "http://0.0.0.0:8000")
SERV_PORT = os.getenv("SERV_PORT", 8001)

app = Flask(__name__)

with open("symkey.pem", "rb") as f:
    key = f.read()
cipher = AESCipher(key)

with open("./ShadeProxyPriv.pem", "rb") as f:
    private_key = f.read()

# rsa_private_key = RSA.importKey(private_key)
# rsa_private_key = PKCS1_OAEP.new(rsa_private_key)


@app.route("/submit", methods=["POST"])
def handle_post():
    form_data = request.form.to_dict()
    assert "payload" in form_data and "user_id" in form_data, "ERROR: no request given"

    encrypted_payload = form_data.get("payload")

    user_id = form_data.get("user_id")
    user_request = cipher.decrypt(encrypted_payload.encode())

    user_uuid = form_data.get("user_uuid")

    # print(f'Got request from {user_id} to fetch {user_request}')

    response = requests.get(user_request)
    # print(f'fetched page, this big: {len(response.content)}')

    encrypted_response = cipher.encrypt(response.content)
    # print(f'encrypted response len: {len(encrypted_response)}')
    chunks = pad_and_chunk(encrypted_response, CHUNK_SIZE)

    # print(f'chunk count: {len(chunks)}')

    submit_chunks_to_dw(chunks, DW_ADDRESS, user_id, user_uuid)

    return "Success.", 200

@app.route("/stop_telemetry", methods=["POST"])
def stop_telemetry():
    os.system('kill $(cat ../../telemetry.pid)')
    print('killed telemetry')
    return "Success.", 200

if __name__ == "__main__":
    app.run("0.0.0.0", port=SERV_PORT, debug=True)

    # for chunk_size in [512000, 1024000, 2048000, 4096000]:
    #     response = requests.get('https://cnn.com')
    #     print(f'fetched page, this big: {len(response.content)}')
    #     encrypted_response = cipher.encrypt(response.content)
    #     print(f'encrypted response len: {len(encrypted_response)}')
    #     chunks = pad_and_chunk(encrypted_response, chunk_size)

    #     print(f'chunk count: {len(chunks)}')
    #     print(f'final size: {len(chunks) * chunk_size}')

    # submit_chunks_to_dw(chunks, DW_ADDRESS, "bbbb", uuid.uuid4())
