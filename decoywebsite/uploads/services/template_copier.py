import os
import random
from bs4 import BeautifulSoup
import redis
from django.contrib.staticfiles import finders
from uploads.services import leaf_builder
from uploads.models import Payloads
import base64
from decoywebsite.settings import REDIS_HOST, REDIS_PORT

# from decoywebsite.settings import BASE_DIR
BASE_DIR = ""
TEMPLATE = "{% static '"
TEMPLATE2 = "' %}"


def choose_random_template(template_folder_path: str) -> str:
    # templates = []
    # for potential_template in os.listdir(template_folder_path):
    #     if potential_template.endswith('.html') and not potential_template.startswith(leaf_builder.FAKE_LEAF_IDENTIFIER):
    #         templates.append(potential_template)
    # return os.path.join(template_folder_path, templates[random.randint(0, len(templates) - 1)])
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    try:
        index_size = int(r.get("index-size"))
    except:
        index_size = 2
    return os.path.join(template_folder_path, f"indexollo-q{index_size}.html")


def extract_leafs_from_template(template_path: str) -> list:
    with open(template_path, "r") as template:
        raw_page = template.read()
    soup = BeautifulSoup(raw_page, "html.parser")

    template_files = []
    # TODO: Add other forms of static data here in the future if needed
    for data in soup(["img"]):
        # Remove tags
        raw_src = data.attrs["src"]
        first_quotation = raw_src.find("'")
        second_quotation = raw_src.find("'", first_quotation + 1)
        template_files.append(raw_src[first_quotation + 1 : second_quotation])
    return template_files


def make_covert_template(
    template_path: str,
    covert_files: list,
    total_number_of_templates_needed: int,
    template_number: int,
    user_id:str,
):
    with open(template_path, "r") as template:
        raw_page = template.read()
    soup = BeautifulSoup(raw_page, "html.parser")

    for i, data in enumerate(soup(["img"])):
        if i >= len(covert_files):
            break
        data.attrs["src"] = TEMPLATE + covert_files[i] + TEMPLATE2
    covert_template_path = leaf_builder.__create_fake_name(template_path, template_number, user_id)
    with open(covert_template_path, "w+") as template_file:
        html_text = str(soup).replace(
            "VAL:000", f"VAL:{str(total_number_of_templates_needed):0>3}"
        )
        template_file.write(html_text)

    return os.path.basename(covert_template_path)



# def perform_drr_fetch(user_id, uuid):
#     # TODO: make leaf names represent user ids somehow!!!
#     print('why the hell is this being called?')
#     template_path = choose_random_template(os.path.join(BASE_DIR, "uploads/templates/"))
#     extracted_template_leafs = extract_leafs_from_template(template_path)
#     leaf_absolute_paths = []
#     for leaf in extracted_template_leafs:
#         result = finders.find(leaf)
#         assert result, f"ERROR: we have some problem with the template file - {leaf}"
#         leaf_absolute_paths.append(result)

#     payloads = Payloads.objects.filter(destination=user_id)
#     if len(payloads) == 0:
#         # print('INFO: inbox was empty')
#         return

#     if payloads[0].total != len(payloads):
#         return

#     payload = bytes()

#     for payload_object in payloads:
#         payload += base64.b64decode(str(payload_object.content))

#     data_to_be_written = payload

#     # NOTE: YOU ARE IN THE WRONG FUNCTION

#     covert_leafs = leaf_builder.write_to_files(
#         leaf_absolute_paths, extracted_template_leafs, data_to_be_written
#     )

#     covert_template_name = make_covert_template(template_path, covert_leafs)

#     r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
#     r.set(uuid, covert_template_name)
#     payloads.delete()
#     return covert_template_name


def perform_alternative_drr_fetch(full_payload, uuid, user_id) -> list:
    template_path = choose_random_template(os.path.join(BASE_DIR, "uploads/templates/"))
    extracted_template_leafs = extract_leafs_from_template(template_path)
    leaf_absolute_paths = []
    template_capacity = 0
    for leaf in extracted_template_leafs:
        result = finders.find(leaf)
        assert result, f"ERROR: we have some problem with the template file - {leaf}"
        leaf_absolute_paths.append(result)
        template_capacity += os.path.getsize(result)

    # print(f'Template capacity is: {template_capacity}')

    covert_templates = []
    remaining_data = len(full_payload)
    total_number_of_templates_needed = leaf_builder.get_total_number_of_templates(
        len(leaf_absolute_paths), template_capacity, remaining_data
    )
    # print(f'templates needed: {total_number_of_templates_needed}')

    template_number = 0

    while remaining_data > 0:
        size_to_write = leaf_builder.get_data_to_write_length(
            len(leaf_absolute_paths), template_capacity, remaining_data
        )
        data_to_be_written = full_payload[
            len(full_payload)
            - remaining_data : len(full_payload)
            - remaining_data
            + size_to_write
        ]

        # TODO: Fix leaf fake leaf names here
        covert_leafs = leaf_builder.write_to_files(
            leaf_absolute_paths, extracted_template_leafs, data_to_be_written, template_number, user_id
        )

        # TODO: Fix fake template names here
        covert_templates.append(
            make_covert_template(
                template_path, covert_leafs, total_number_of_templates_needed, template_number, user_id
            )
        )

        remaining_data -= size_to_write
        template_number += 1

    # response_storage[uuid] = covert_template_name
    # print("WE ARE HERE AND WRITING TO REDIS")
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    r.rpush(uuid, *covert_templates)

    return covert_templates

