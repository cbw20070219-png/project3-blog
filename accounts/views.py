from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def register(request):
    """注册新用户：注册成功后直接登录，并回到博客首页。"""
    if request.method != "POST":
        # 首次访问：显示空白注册表单。
        form = UserCreationForm()
    else:
        # 提交了数据：校验用户名、密码与确认密码。
        form = UserCreationForm(data=request.POST)
        if form.is_valid():
            new_user = form.save()
            login(request, new_user)
            return redirect("blogs:index")

    # 显示空表单或带错误信息的表单。
    return render(request, "registration/register.html", {"form": form})
