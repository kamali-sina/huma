from django.urls import path
from uploads import views

app_name = "uploads"
urlpatterns = [
    path("writedb", views.write_to_db, name="write_to_db"),
    path("writedbalt", views.write_to_db_alt, name="write_to_db_alt"),
    path("post", views.post_view, name="post"),
    path("change_template", views.change_template, name="change_template"),
    path("get_results", views.get_results, name="get_results"),
    path("set_clients", views.set_clients, name="set_clients"),
    path("is_done", views.is_done, name="is_done"),
]
