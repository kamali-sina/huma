from Crypto.PublicKey import RSA
from Crypto import Random
from Crypto.Cipher import PKCS1_OAEP
import base64
import uploads.services.crypto_handler as crypto_handler
import requests
from uploads.services.template_copier import perform_alternative_drr_fetch
from uploads.services.leaf_builder import FAKE_LEAF_IDENTIFIER
from decoywebsite.settings import SP_ADDRESS

# SP_ADDRESS = "http://<shade_proxy_ip>:8001"
# SP_ADDRESS = "http://0.0.0.0:8001"

with open("./UserPubKey.PEM", "rb") as f:
    user_pub_key_raw = f.read()

user_public_key_hardcoded = crypto_handler.importKey(user_pub_key_raw)


def validate_credentials(user_id, msg, user_signature):
    # NOTE: we use hardcoded credentials now, but the user public key should be fetched using their IDs here
    user_public_key = user_public_key_hardcoded
    return crypto_handler.verify(
        msg.encode(), base64.b64decode(user_signature), user_public_key
    )


def check_credentials(user_id, msg, msg_signature):
    return validate_credentials(user_id, msg, msg_signature)


def is_huma_request(parsed_body):
    return "X-Humz" in parsed_body


def is_huma_fetch_request(msg: str):
    if msg.startswith("fetching"):
        return True
    return False


def is_huma_page(page_address):
    return page_address.find(FAKE_LEAF_IDENTIFIER) != -1


def forward_to_SP(user_id, user_request, user_uuid):
    data = {}
    data["user_id"] = user_id
    data["payload"] = user_request
    data["user_uuid"] = user_uuid
    requests.post(SP_ADDRESS + "/submit", data=data)


def huma_handler(parsed_body, uuid):
    if "X-Humz" in parsed_body and "X-Sigz" in parsed_body and "X-Reqz" in parsed_body:
        user_id = parsed_body["X-Humz"][0]
        msg_signature = parsed_body["X-Sigz"][0]
        msg = parsed_body["X-Reqz"][0]
    else:
        return

    if not check_credentials(user_id, msg, msg_signature):
        # print('ERROR: user was not authenticated')
        return
    # print("user successfully authenticated")
    # print(f'processing {msg}')

    if is_huma_fetch_request(msg):
        # perform_alternative_drr_fetch(user_id, uuid)
        pass
    else:
        forward_to_SP(user_id, msg, uuid)
        # print('data successfully forwarded to SP')
    # print('user is ' + str())
