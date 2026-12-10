"""Defines URL patterns for blogs."""

from django.urls import path

from . import views

app_name = "blogs"
urlpatterns = [
    # 首页：全部博文
    path("", views.index, name="index"),
    # 写一篇新博文
    path("new_post/", views.new_post, name="new_post"),
    # 编辑已有博文
    path("edit_post/<int:post_id>/", views.edit_post, name="edit_post"),
]
