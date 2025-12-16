import requests
from time import time
from Crypto.PublicKey import RSA
from Crypto import Random
import ast

from Crypto.PublicKey import RSA
from Crypto import Random
from Crypto.Cipher import PKCS1_OAEP
import base64

# key = RSA.generate(2048)
# private_key = key.export_key('PEM')
# public_key = key.publickey().exportKey('PEM')
# with open("pub.pem", 'wb') as f:
#     f.write(public_key)

# with open("priv.pem", 'wb') as f:
#     f.write(private_key)

# def rsa_encrypt_decrypt():
# rsa_private_key = RSA.importKey(private_key)
# rsa_private_key = PKCS1_OAEP.new(rsa_private_key)
# decrypted_text = rsa_private_key.decrypt(encrypted_text)

#     print('your decrypted_text is : {}'.format(decrypted_text))

message = "s"
message = str.encode(message)

with open("../../pub.pem", "rb") as f:
    public_key = f.read()

rsa_public_key = RSA.importKey(public_key)
rsa_public_key = PKCS1_OAEP.new(rsa_public_key)
encrypted_text = rsa_public_key.encrypt(message)

base64_encoded_message = base64.encodebytes(encrypted_text).decode()
# print(base64_encoded_message)
# print(len(base64_encoded_message))

# print(base64.decodebytes(x))


total_times = []
for i in range(1000):
    start_time = time()
    r = requests.post("http://127.0.0.1:8000/", data={"X-Humz": base64_encoded_message})
    total_time = time() - start_time
    total_times.append(total_time)

with open("huma_huma_client_side_results.csv", "w") as f:
    for t in total_times:
        f.write(str(t) + "\n")
