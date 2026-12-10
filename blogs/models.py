from django.contrib.auth.models import User
from django.db import models


class BlogPost(models.Model):
    """一篇博文。"""

    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发表时间", auto_now_add=True)
    # 每篇博文属于一个用户；删除账号时，其名下的博文一并删除。
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        # 默认按发表时间倒序排列，最新的一篇在最前面。
        ordering = ["-date_added"]

    def __str__(self):
        """在 admin 和 shell 中显示博文标题。"""
        return self.title
