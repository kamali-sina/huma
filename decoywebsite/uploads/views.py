from django.shortcuts import render
from django.conf import settings
from django.http.response import HttpResponse
from django.views.generic import CreateView
from django.contrib import messages
from .services.huma_handler import huma_handler, is_huma_request, is_huma_page
from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotAcceptable
from urllib import parse
import redis
from uuid import uuid4
from .models import Review, Payloads, StartTime, EndTime
from time import time
from django.contrib.staticfiles import finders
from uploads.services import template_copier
import base64
from decoywebsite.settings import REDIS_HOST, REDIS_PORT, SP_ADDRESS
import os
import requests

# DEFAULT_DELETE_REDIS = True


def reset_redis(user_uuid):
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    r.delete(user_uuid)


def check_if_user_has_something_in_store(user_uuid, no_pop=False):
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    if no_pop:
        value = r.lindex(user_uuid, 0)
    else:
        value = r.lpop(user_uuid)
    return value


def stop_telemetry():
    os.system('kill $(cat ../../telemetry.pid)')
    print('killed telemetry')
    requests.post(SP_ADDRESS + "/stop_telemetry")


def save_preparation_times():
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    clients = int(r.get('client_count'))

    response_times = []
    for i in range(clients):
        obj = EndTime.objects.get(huma_id=str(i))
        response_times.append(obj.time)

    FOLDER_NAME = '../../preparation_results'
    FILE_NAME = f'{FOLDER_NAME}/client_results_{clients}.csv'

    if not os.path.exists(FOLDER_NAME):
        os.mkdir(FOLDER_NAME)

    with open(FILE_NAME, 'w') as f:
        f.write('\n'.join(list(map(str,response_times))))
    
    r.set('test_done', 'yes')
    # print('test done is set')


class ResponseThen(HttpResponse):
    def __init__(
        self,
        data,
        returned_page,
        then_callback,
        parsed_body,
        user_uuid,
        start_time,
        **kwargs,
    ):
        super().__init__(data, **kwargs)
        self.then_callback = then_callback
        self.returned_page = returned_page
        self.parsed_body = parsed_body
        self.start_time = start_time
        self.user_uuid = user_uuid

    def close(self):
        super().close()

        # if is_huma_page(self.returned_page) and DEFAULT_DELETE_REDIS:
        #     reset_redis(self.user_uuid)

        if not is_huma_request(self.parsed_body):
            return

        user_id = self.parsed_body["X-Humz"][0]

        # print('real thing:')
        # print(self.start_time)
        try:
            StartTime.objects.create(huma_id=user_id, time=self.start_time)
        except:
            pass

        # print('created thing:')
        # print(obj.time)

        self.then_callback(self.parsed_body, self.user_uuid)

        # end_time = time()
        # total_time_took = end_time - self.start_time
        # with open("../huma_huma_server_side_results.csv", "a+") as f:
        #     f.write(str(total_time_took) + '\n')


@api_view(["GET"])
def index(request):
    # template_copier.do_the_thing()
    user_uuid = request.COOKIES.get("uuid")
    start_time = time()
    parsed_body = parse.parse_qs(request.body.decode())
    # if "text" in parsed_body:
    #     Review.objects.create(content=parsed_body['text'][0])

    # -----------------
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    try:
        index_size = int(r.get("index-size"))
    except:
        index_size = 2
    # -----------------

    if not user_uuid:
        user_uuid = str(uuid4())

    fake_page = check_if_user_has_something_in_store(user_uuid)

    if fake_page:
        # print('user has a fake page in store for them')
        # print(fake_page)
        x = fake_page.decode()
        response = ResponseThen(
            render(request, x), x, huma_handler, parsed_body, user_uuid, start_time
        )
    else:
        # ans = b'indexollo.html'.decode()
        ans = f"indexollo-q{index_size}.html"
        response = ResponseThen(
            render(request, ans), ans, huma_handler, parsed_body, user_uuid, start_time
        )

    response.set_cookie("uuid", user_uuid)

    return response


@api_view(["POST"])
def write_to_db(request):
    # TODO: not so important for an MVP, but this api should definitely be authenticated
    parsed_body = parse.parse_qs(request.body.decode())
    if "user_id" not in parsed_body or "payload" not in parsed_body:
        raise NotAcceptable("Post message was incomplete")

    for i, payload in enumerate(parsed_body["payload"]):
        Payloads.objects.create(
            destination=parsed_body["user_id"][0],
            content=payload,
            num=i,
            total=parsed_body["total"][0],
        )

    return Response("Success", status=201)


@api_view(["POST"])
def write_to_db_alt(request):
    # TODO: not so important for an MVP, but this api should definitely be authenticated
    parsed_body = parse.parse_qs(request.body.decode())
    if "user_id" not in parsed_body or "payload" not in parsed_body:
        raise NotAcceptable("Post message was incomplete")

    full_payload = bytes()
    user_uuid = parsed_body["user_uuid"][0]
    user_id = parsed_body["user_id"][0]

    for payload_chunk in parsed_body["payload"]:
        full_payload += base64.b64decode(str(payload_chunk))

    template_copier.perform_alternative_drr_fetch(full_payload, user_uuid, user_id)

    # END HERE
    end_time = time()
    start_time = StartTime.objects.get(huma_id=user_id).time
    try:
        EndTime.objects.create(huma_id=user_id, time=end_time-start_time)
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
        client_count = int(r.get('client_count'))
        if client_count is not None:
            if EndTime.objects.count() >= client_count:
                stop_telemetry()
                save_preparation_times()
    except Exception as e:
        print(e)
        pass

    return Response("Success", status=201)


@api_view(["POST"])
def post_view(request):
    # template_copier.do_the_thing()
    user_uuid = request.COOKIES.get("uuid")
    start_time = time()
    parsed_body = parse.parse_qs(request.body.decode())

    # print(parsed_body)

    Review.objects.create(content=parsed_body["text"][0])

    if not user_uuid:
        user_uuid = uuid4()

    response = ResponseThen(
        "success!",
        "success!",
        huma_handler,
        parsed_body,
        user_uuid,
        start_time,
        status=200,
    )

    response.set_cookie("uuid", user_uuid)

    return response


@api_view(["POST"])
def change_template(request):
    # template_copier.do_the_thing()
    parsed_body = parse.parse_qs(request.body.decode())
    new_size = int(parsed_body["index-size"][0])

    print(f"new size is:{new_size}")

    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    r.set("index-size", new_size)
    return Response("Success", status=201)


@api_view(["GET"])
def get_results(request):
    parsed_body = parse.parse_qs(request.body.decode())

    clients = int(parsed_body['clients'][0])
    start_from = int(parsed_body['start_from'][0])

    response_times = []
    try:
        for i in range(start_from, start_from + clients):
            obj = EndTime.objects.get(huma_id=str(i))
            response_times.append(obj.time)
    except:
        response = Response(status=404, data={})
        return response

    # ans = b'indexollo.html'.decode()
    response_data = {'reponse_times': response_times}
    response = Response(data=response_data, status=200)

    return response


@api_view(["GET"])
def set_clients(request):
    parsed_body = parse.parse_qs(request.body.decode())

    clients = int(parsed_body['clients'][0])

    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    r.set('client_count', clients)

    # response_data = {'reponse_times': response_times}
    response = Response(status=200)

    return response

@api_view(["GET"])
def is_done(request):

    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    done = r.get('test_done')
    # print(f'this was done: {done}')

    if done is not None:
        response = Response(status=200)
    else:
        response = Response(status=400)

    return response
