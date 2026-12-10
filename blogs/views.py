from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """首页：按发表时间倒序显示全部博文。

    未登录的访客也能访问（第 19-5 题要求“所有博文公开可读”）。
    """
    posts = BlogPost.objects.select_related("owner")
    return render(request, "blogs/index.html", {"posts": posts})


@login_required
def new_post(request):
    """写一篇新博文。

    只有登录用户才能进入；作者不是表单字段，而是由视图直接赋成当前用户，
    避免有人在提交数据里伪造作者。
    """
    if request.method != "POST":
        # 首次访问：给一个空表单。
        form = BlogPostForm()
    else:
        # 提交了数据：绑定表单并校验。
        form = BlogPostForm(data=request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "博文已发表。")
            # 保存后重定向，避免刷新页面时重复提交。
            return redirect("blogs:index")

    # 显示空表单或带错误信息的表单。
    return render(request, "blogs/new_post.html", {"form": form})


@login_required
def edit_post(request, post_id):
    """编辑已有博文。

    进入表单处理之前先校验作者：不是本人一律返回 404，
    这样既不会把表单交给别人，也不会泄露“这篇博文存在”。
    """
    post = get_object_or_404(BlogPost, id=post_id)

    if post.owner != request.user:
        raise Http404("只能编辑自己发表的博文。")

    if request.method != "POST":
        # 首次访问：用现有内容预填表单。
        form = BlogPostForm(instance=post)
    else:
        # 提交了数据：绑定表单并校验。
        form = BlogPostForm(instance=post, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "博文已更新。")
            return redirect("blogs:index")

    return render(request, "blogs/edit_post.html", {"post": post, "form": form})
