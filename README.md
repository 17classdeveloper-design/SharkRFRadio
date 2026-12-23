# SpotLink 网站

用于 App Store Connect 的营销、隐私政策和技术支持静态页面。内容基于 SpotLink App 工程的当前实现，参考 TraderMap 的多语言目录结构。

官网提供 **10 种语言版本**，包括英语、简体中文、繁体中文、日语、德语、法语、西班牙语、意大利语、巴西葡萄牙语和欧洲葡萄牙语。App 界面目前支持英语、简体中文和繁体中文。

生成和校验只需 Python 3.9 或更高版本。页面不依赖 JavaScript，不加载远程字体、分析脚本或跟踪 Cookie。

## App Store Connect 网址

本仓库已启用 GitHub Pages，网站使用以下网址。更新后请等待部署完成；提交审核前应确认这些网址可在未登录状态正常访问。

| 语言 | 营销网址 | 隐私政策网址 | 技术支持网址 |
| --- | --- | --- | --- |
| English | https://17classdeveloper-design.github.io/SharkRFRadio/en/ | https://17classdeveloper-design.github.io/SharkRFRadio/en/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/en/support/ |
| 简体中文 | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hans/ | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hans/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hans/support/ |
| 繁體中文 | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hant/ | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hant/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/zh-hant/support/ |
| 日本語 | https://17classdeveloper-design.github.io/SharkRFRadio/ja/ | https://17classdeveloper-design.github.io/SharkRFRadio/ja/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/ja/support/ |
| Deutsch | https://17classdeveloper-design.github.io/SharkRFRadio/de/ | https://17classdeveloper-design.github.io/SharkRFRadio/de/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/de/support/ |
| Français | https://17classdeveloper-design.github.io/SharkRFRadio/fr/ | https://17classdeveloper-design.github.io/SharkRFRadio/fr/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/fr/support/ |
| Español | https://17classdeveloper-design.github.io/SharkRFRadio/es/ | https://17classdeveloper-design.github.io/SharkRFRadio/es/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/es/support/ |
| Italiano | https://17classdeveloper-design.github.io/SharkRFRadio/it/ | https://17classdeveloper-design.github.io/SharkRFRadio/it/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/it/support/ |
| Português (Brasil) | https://17classdeveloper-design.github.io/SharkRFRadio/pt-br/ | https://17classdeveloper-design.github.io/SharkRFRadio/pt-br/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/pt-br/support/ |
| Português (Portugal) | https://17classdeveloper-design.github.io/SharkRFRadio/pt-pt/ | https://17classdeveloper-design.github.io/SharkRFRadio/pt-pt/privacy/ | https://17classdeveloper-design.github.io/SharkRFRadio/pt-pt/support/ |

[打开 SpotLink 语言选择页](https://17classdeveloper-design.github.io/SharkRFRadio/)

语言切换保留当前页面类型。巴西和葡萄牙分别使用 `pt-BR` 和 `pt-PT`，网址路径使用小写。隐私政策无需登录或接受 Cookie 即可阅读。

## 联系渠道

- 技术问题、反馈和功能建议：[GitHub Issues](https://github.com/17classdeveloper-design/SharkRFRadio/issues)。提交需要 GitHub 账号，内容公开。
- 隐私请求、敏感信息及不使用 GitHub 的用户：[17class.developer@gmail.com](mailto:17class.developer@gmail.com)。
- 运营方：17ClassDeveloper。App 为独立配套工具，不代表 SharkRF 厂商。

## 本地预览与维护

在本仓库运行：

```bash
python3 tools/generate_site.py
python3 tools/validate_site.py
python3 -m http.server 4314 --bind 127.0.0.1
```

打开 http://127.0.0.1:4314/zh-hans/ 。生成页面使用相对路径，可从独立域名根目录或 GitHub 项目子目录提供服务。

```text
content/site.json       语言列表与顺序、品牌、邮箱、Issues、正式基础网址、更新日期
content/<locale>.json   每种语言的完整文案，字段与 en.json 对齐
tools/generate_site.py  页面、语言入口、404、sitemap 生成器
tools/validate_site.py  链接、锚点、语言与元数据检查
assets/                 共享样式、图标、App 演示截图
<locale>/               可直接发布的首页及 privacy/、support/ 子页面
docs/content-audit.md   文案依据及提交前需要核对的事项
```

修改文案后运行生成器与校验器，不直接改生成的 HTML。App 截图来自项目中的 `docs/design/verification/iphone-console.png`，为简体中文演示数据；页面明确标识它不是实时用户数据。

## GitHub Pages 发布

本项目没有依赖构建步骤，推荐从 `main` 分支根目录发布。`.nojekyll` 已加入。

1. 将生成内容提交并推送到 `origin/main`。
2. 在 GitHub 仓库 **Settings → Pages → Build and deployment** 中选择 **Deploy from a branch**。
3. 选择 **main**、**/ (root)**，保存并等待部署成功。
4. 打开上述 30 个网址，确认未登录也可访问，再填写到 App Store Connect。

如果已经配置其他发布分支，请按实际配置部署。启用 Pages 不会改变仓库或 Issues 的访问权限；本仓库已由用户设为 public，Issues 已验证开启。

## Apple 字段说明

- **Privacy Policy URL**：填写对应语言的隐私页面。[Apple 隐私信息说明](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/)
- **Support URL**：填写支持页面，内含实际邮箱与 Issues 联系入口。[Apple 版本字段说明](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information)
- **Marketing URL**：填写该语言的产品介绍首页，非 GitHub 仓库链接。
- App 内也应提供易于找到的隐私政策链接；本次仅制作网站，未修改 App。[Apple 审核指南 5.1.1](https://developer.apple.com/app-store/review/guidelines/#privacy)
- App Privacy 数据标签需单独根据实际提交版本及服务方的数据保留情况填写，不应仅凭“主要本地处理”直接选择“未收集数据”。
