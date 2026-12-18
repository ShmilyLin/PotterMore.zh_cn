# PotterMore.zh_cn

J.K.罗琳原创文集的非官方简体中文译本，收录 94 篇文章。

[打开本地网站](docs/index.html) · [完整说明与部署步骤](rowling-archive-zh/README.md) · [收录清单](rowling-archive-zh/ARTICLES.md)

## 仓库内容

- `docs/` 保存可直接发布的网站、文章和图片。
- `rowling-archive-zh/` 保存译稿、来源清单、构建脚本和校验工具。
- 项目代码采用 [MIT License](LICENSE)。原文、角色、插图及标识的权利说明见[项目说明](rowling-archive-zh/README.md)。

## GitHub Pages

在仓库的 **Settings → Pages** 中选择 **Deploy from a branch**，发布分支选 `master`，目录选 `/docs`，然后保存。

## 维护

修改译稿或样式后，在仓库根目录重新生成并校验。

```sh
python3 -B rowling-archive-zh/build.py
python3 -B rowling-archive-zh/check.py
```

构建仅使用 Python 标准库，无需安装依赖。网站也可直接用浏览器打开 `docs/index.html` 阅读。
