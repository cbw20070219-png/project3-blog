from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """首页：按发表时间倒序显示全部博文（最新的在最上面）。"""
    posts = BlogPost.objects.all()
    return render(request, "blogs/index.html", {"posts": posts})


def new_post(request):
    """写一篇新博文：GET 显示空表单，POST 校验并保存。"""
    if request.method != "POST":
        # 首次访问：给一个空表单。
        form = BlogPostForm()
    else:
        # 提交了数据：绑定表单并校验。
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            form.save()
            # 保存后重定向，避免刷新页面时重复提交。
            return redirect("blogs:index")

    # 显示空表单或带错误信息的表单。
    return render(request, "blogs/new_post.html", {"form": form})


def edit_post(request, post_id):
    """编辑已有博文：GET 用原内容预填，POST 校验并保存。"""
    post = get_object_or_404(BlogPost, id=post_id)

    if request.method != "POST":
        # 首次访问：用现有内容预填表单。
        form = BlogPostForm(instance=post)
    else:
        # 提交了数据：绑定表单并校验。
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("blogs:index")

    return render(request, "blogs/edit_post.html", {"post": post, "form": form})
