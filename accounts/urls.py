"""Defines URL patterns for accounts."""

from django.urls import include, path

from . import views

app_name = "accounts"
urlpatterns = [
    # 直接复用 Django 内置的认证路由：login/、logout/、password_change/ 等。
    path("", include("django.contrib.auth.urls")),
    # 注册页面（Django 没有内置注册视图，需要自己写）。
    path("register/", views.register, name="register"),
]
