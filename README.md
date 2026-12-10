# Blog —— Python 程序设计 项目三：Web 开发

基于 Django 的博客系统，对应教材第 18、19 章，完成作业 **19-1. Blog** 与 **19-5. Protected Blog**。

- 项目名：`Blog`
- 应用：`blogs`（博文）、`accounts`（账户）
- 数据模型：`BlogPost(title, text, date_added, owner)`
- 运行环境：Python 3.15 + Django 6.1.4 + SQLite

## 1. 作业要求与实现位置

| 作业要求 | 实现位置 |
| --- | --- |
| 创建名为 Blog 的项目、名为 blogs 的应用 | `Blog/settings.py`、`blogs/` |
| `BlogPost` 含 title、text、date_added 字段 | `blogs/models.py` |
| 创建超级用户，在 admin 中添加几篇短博文 | `blogs/admin.py`；示例数据见文末“演示账号” |
| 首页按时间顺序显示全部博文 | `blogs/views.py::index`、`blogs/templates/blogs/index.html` |
| 新建博文表单、编辑博文表单 | `blogs/forms.py`、`new_post()`、`edit_post()` |
| 每篇博文关联一个用户 | `BlogPost.owner`（外键到 `User`） |
| 所有博文公开可读 | 首页不加 `@login_required`，未登录也能查看 |
| 只有注册用户能发布 / 编辑 | `@login_required` 装饰 `new_post()`、`edit_post()` |
| 编辑前校验“是不是自己的博文” | `edit_post()` 中 `if post.owner != request.user: raise Http404` |

## 2. 功能

- **公开浏览**：首页按发表时间倒序显示所有博文（标题、作者、时间、正文）。
- **注册 / 登录 / 退出**：复用 Django 内置认证视图，另实现注册页，注册成功后自动登录。
- **写博文**：登录后进入表单，作者由视图自动写入当前用户，表单里没有“作者”字段，无法伪造。
- **编辑博文**：只有作者本人能打开编辑页并提交；其他人的请求返回 404，且校验发生在处理表单之前。
- **后台管理**：`/admin/` 中可增删改博文，列表显示作者、支持按作者/时间筛选与搜索。

## 3. 目录结构

```
Blog/
├─ manage.py
├─ db.sqlite3                 # 含示例数据，便于直接运行
├─ requirements.txt
├─ Blog/                      # 项目配置
│  ├─ settings.py             # 应用注册、模板目录、登录跳转、时区
│  ├─ urls.py                 # admin / accounts / blogs 三组路由
│  ├─ asgi.py  wsgi.py
├─ blogs/                     # 博文应用
│  ├─ models.py               # BlogPost：title / text / date_added / owner
│  ├─ admin.py                # 后台注册与列表配置
│  ├─ forms.py                # BlogPostForm（只暴露 title、text）
│  ├─ views.py                # index / new_post / edit_post
│  ├─ urls.py                 # 应用路由，app_name = "blogs"
│  ├─ tests.py                # 13 个测试
│  ├─ migrations/             # 0001 建表，0002 增加 owner
│  ├─ static/blogs/style.css
│  └─ templates/blogs/        # index.html、new_post.html、edit_post.html
├─ accounts/                  # 账户应用
│  ├─ urls.py                 # 内置认证路由 + register/
│  ├─ views.py                # register()
│  ├─ tests.py                # 7 个测试
│  └─ templates/              # （模板统一放在项目级 templates/）
├─ templates/                 # 项目级模板
│  ├─ base.html               # 导航、登录态、消息提示
│  └─ registration/           # login.html、register.html、logged_out.html
└─ docs/screenshots/          # 运行截图
```

## 4. 环境与依赖

- Python 3.12+（开发环境为 3.15.1）
- Django 6.1.4
- tzdata（Windows 上 `Asia/Shanghai` 时区需要）

```bash
python -m venv venv
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate

python -m pip install -r requirements.txt
```

## 5. 快速开始

仓库里已经附带含示例数据的 `db.sqlite3`，克隆后可直接运行：

```bash
python manage.py runserver
```

浏览器打开 <http://127.0.0.1:8000/>。

若想从零重建数据库：

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

然后登录 `/admin/`，在 `Blogs → Blog posts` 里添加两三篇博文，首页即可看到。

> 说明：`db.sqlite3` 已提交到仓库，方便老师直接查看数据与后台；如需干净环境，删除该文件后执行上面的重建命令即可。

## 6. 演示账号

| 用户名 | 密码 | 说明 |
| --- | --- | --- |
| `admin` | `BlogAdmin2026!` | 超级用户，可进入 `/admin/` |
| `bob` | `BobPass2026!` | 普通用户，用于演示“不能编辑他人博文” |

示例博文均由 `admin` 发表。

## 7. 路由表

| URL | 名称 | 视图 | 是否需要登录 |
| --- | --- | --- | --- |
| `/` | `blogs:index` | `index` | 否（公开） |
| `/new_post/` | `blogs:new_post` | `new_post` | 是 |
| `/edit_post/<post_id>/` | `blogs:edit_post` | `edit_post` | 是，且必须是作者 |
| `/accounts/login/` | `accounts:login` | Django `LoginView` | 否 |
| `/accounts/logout/` | `accounts:logout` | Django `LogoutView` | 是（仅 POST） |
| `/accounts/register/` | `accounts:register` | `register` | 否 |
| `/admin/` | `admin:index` | Django admin | 是（staff） |

## 8. 数据模型

```python
class BlogPost(models.Model):
    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    date_added = models.DateTimeField("发表时间", auto_now_add=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE,
                              related_name="blog_posts", verbose_name="作者")
```

- `date_added` 用 `auto_now_add=True`，由数据库自动写入，用户无法伪造发表时间。
- `owner` 用外键关联 `User`，`on_delete=CASCADE`：删除账号时其博文一并删除。
- `Meta.ordering = ["-date_added"]`，默认最新在前；首页“从新到旧”由此保证。

数据库演进分两步，对应作业的两个部分：

1. `0001_initial`：`title`、`text`、`date_added`（19-1）；
2. `0002_blogpost_owner`：增加 `owner` 外键（19-5），对已有博文使用一次性默认作者，与课件中 `Topic.owner` 的迁移做法一致。

## 9. 关键设计

**作者由视图赋值，而不是表单字段**

```python
post = form.save(commit=False)   # 先不写库
post.owner = request.user        # 补上作者
post.save()                      # 再保存
```

`BlogPostForm.fields` 只有 `title`、`text`，即使有人在请求里加上 `owner=2`，也不会被采纳。

**编辑前先校验作者**

```python
post = get_object_or_404(BlogPost, id=post_id)
if post.owner != request.user:
    raise Http404("只能编辑自己发表的博文。")
```

校验放在 `if request.method == "POST"` 之前，保证任何人都不可能把别人的博文提交进表单处理流程；返回 404 而不是 403，避免泄露“这篇博文存在”。

**退出登录必须用 POST**

Django 的 `LogoutView` 只接受 POST，所以 `base.html` 里用表单加 `{% csrf_token %}` 实现退出，而不是普通链接（链接会返回 405）。

**模板继承**

`templates/base.html` 统一放导航、登录状态和消息提示，各页面 `{% extends "base.html" %}` 后只填 `{% block content %}`；导航只维护一处。

## 10. 测试

```bash
python manage.py test
```

共 20 个测试，覆盖：

- 模型：`__str__`、默认倒序；
- 公开访问：未登录可看首页、看不到编辑入口；
- 发布：未登录被重定向到登录页、作者自动为当前用户、非法输入不写库；
- 编辑：作者可改、非作者 404 且数据不变、未登录重定向、不存在的 id 404；
- 账户：注册成功自动登录、密码不一致不建号、登录成功/失败、退出仅接受 POST。

## 11. 与课件（Learning Log）的对应关系

| 课件 | 本项目 |
| --- | --- |
| `ll_project` + `learning_logs` | `Blog` + `blogs` |
| `Topic` / `Entry` | `BlogPost`（单模型，首页直接列出全部博文） |
| `topics()` 加 `@login_required`、按 owner 过滤 | 首页保持公开，改为 `new_post()` / `edit_post()` 加 `@login_required` |
| `topic.owner != request.user → Http404` | `post.owner != request.user → Http404` |
| `accounts` 应用 + `UserCreationForm` | 同左（`accounts/views.py::register`） |

## 12. 运行截图

| 首页（游客，只读） | 登录页 |
| --- | --- |
| ![首页-游客](docs/screenshots/01-home-guest.png) | ![登录](docs/screenshots/02-login.png) |

| 首页（作者登录后，出现“编辑”） | 写博文 |
| --- | --- |
| ![首页-作者](docs/screenshots/03-home-author.png) | ![写博文](docs/screenshots/04-new-post.png) |

| 编辑博文（预填原内容） | 后台管理 |
| --- | --- |
| ![编辑](docs/screenshots/05-edit-post.png) | ![后台](docs/screenshots/06-admin-posts.png) |

另一位用户（bob）访问 `admin` 的博文编辑页，返回 404：

![404](docs/screenshots/07-404-not-owner.png)

## 13. 提交清单

- [x] 源码（`Blog/`、`blogs/`、`accounts/`、`templates/`）
- [x] 依赖清单（`requirements.txt`）
- [x] 必要数据（`db.sqlite3` 已含示例博文；也可按第 5 节重建）
- [x] 说明文档（本 README）
- [x] 真实提交记录（`git log` 分为 19-1、19-5 两次功能提交）
- [ ] 推送至 GitHub 并开放权限；实验报告另附
