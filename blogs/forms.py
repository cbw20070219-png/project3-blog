from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """新增 / 编辑博文共用的表单：只提交标题和正文。

    date_added 由模型自动填写，owner（作者）由视图赋值，
    两者都不出现在表单里，避免用户伪造发表时间或作者。
    """

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {"title": "标题", "text": "正文"}
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "给博文起个标题"}),
            "text": forms.Textarea(attrs={"rows": 12, "placeholder": "写点什么……"}),
        }
