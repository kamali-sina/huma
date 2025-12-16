import base64
import hashlib
from Crypto import Random
from Crypto.Cipher import AES
import os
from unidecode import unidecode


class AESCipher(object):
    def __init__(self, key: bytes):
        self.bs = AES.block_size
        self.key = hashlib.sha256(key).digest()

    def encrypt(self, raw: bytes):
        assert type(raw) == bytes, f"type of raw was: {type(raw)}"
        raw = self._pad(raw)
        iv = Random.new().read(AES.block_size)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        # return base64.b64encode(iv + cipher.encrypt(raw))
        return iv + cipher.encrypt(raw)

    def decrypt(self, enc):
        enc = base64.b64decode(enc)
        iv = enc[: AES.block_size]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        return AESCipher._unpad(cipher.decrypt(enc[AES.block_size :])).decode("utf-8")

    def _pad(self, s):
        return s + (
            (self.bs - len(s) % self.bs) * chr(self.bs - len(s) % self.bs).encode()
        )

    @staticmethod
    def _unpad(s):
        return s[: -ord(s[len(s) - 1 :])]


if __name__ == "__main__":
    with open("symkey.pem", "rb") as f:
        key = f.read()

    cipher = AESCipher(key)
