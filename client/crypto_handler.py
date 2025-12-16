import base64
import hashlib
from Crypto import Random
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Signature import PKCS1_v1_5
from Crypto.Hash import SHA512, SHA384, SHA256, SHA, MD5
from base64 import b64encode, b64decode
import os


class AESCipher(object):
    def __init__(self, key: bytes):
        self.bs = AES.block_size
        self.key = hashlib.sha256(key).digest()

    def encrypt(self, raw):
        raw = self._pad(raw)
        iv = Random.new().read(AES.block_size)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        # return iv + cipher.encrypt(raw.encode())
        return base64.b64encode(iv + cipher.encrypt(raw.encode()))

    def decrypt(self, enc):
        # enc = base64.b64decode(enc)
        iv = enc[: AES.block_size]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        return AESCipher._unpad(cipher.decrypt(enc[AES.block_size :])).decode("utf-8")

    def _pad(self, s):
        return s + (self.bs - len(s) % self.bs) * chr(self.bs - len(s) % self.bs)

    @staticmethod
    def _unpad(s):
        return s[: -ord(s[len(s) - 1 :])]


hash = "SHA-256"


def newkeys(keysize=2048):
    random_generator = Random.new().read
    key = RSA.generate(keysize, random_generator)
    private, public = key, key.publickey()
    return public, private


def importKey(externKey):
    return RSA.importKey(externKey)


def getpublickey(priv_key):
    return priv_key.publickey()


# def encrypt(message, pub_key):
#     #RSA encryption protocol according to PKCS#1 OAEP
#     cipher = PKCS1_OAEP.new(pub_key)
#     return cipher.encrypt(message)

# def decrypt(ciphertext, priv_key):
#     #RSA encryption protocol according to PKCS#1 OAEP
#     cipher = PKCS1_OAEP.new(priv_key)
#     return cipher.decrypt(ciphertext)


def sign(message, priv_key, hashAlg="SHA-256"):
    global hash
    hash = hashAlg
    signer = PKCS1_v1_5.new(priv_key)
    if hash == "SHA-512":
        digest = SHA512.new()
    elif hash == "SHA-384":
        digest = SHA384.new()
    elif hash == "SHA-256":
        digest = SHA256.new()
    elif hash == "SHA-1":
        digest = SHA.new()
    else:
        digest = MD5.new()
    digest.update(message)
    return signer.sign(digest)


def verify(message, signature, pub_key):
    signer = PKCS1_v1_5.new(pub_key)
    if hash == "SHA-512":
        digest = SHA512.new()
    elif hash == "SHA-384":
        digest = SHA384.new()
    elif hash == "SHA-256":
        digest = SHA256.new()
    elif hash == "SHA-1":
        digest = SHA.new()
    else:
        digest = MD5.new()
    digest.update(message)
    return signer.verify(digest, signature)


if __name__ == "__main__":
    with open("symkey.pem", "rb") as f:
        key = f.read()

    cipher = AESCipher(key)

    # with open('UserPrivKey.PEM', 'rb') as f:
    #     contents = f.read()
    #     print(contents)

    # priv_key = importKey(contents)
    # print(priv_key.export_key('PEM'))

    # with open('UserPubKey.PEM', 'wb+') as f:
    #     f.write(public.exportKey('PEM'))
    # print(private.exportKey('PEM'))
    # print(public.exportKey('PEM'))
