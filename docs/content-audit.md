# 文案依据与维护说明

功能与隐私核对日期：2026-12-09；名称于 2026-12-10 根据 App 显示名统一为 SpotLink。核对对象为 App 工程的**当前工作区**，其中存在尚未提交的 App 修改；网站描述不等同于已经发布的二进制版本。

## 产品与隐私事实

| 文案事实 | App 中的依据 |
| --- | --- |
| 显示名 SpotLink；Bundle ID `com.17class.SharkRFRadio`；iPhone/iPad；最低系统 26.0 | `SharkRFRadio.xcodeproj/project.xcproj` |
| UID 经 HTTPS 发往 `www.sharkrf.link/api/v1/uid/`；临时 URLSession | `Networking/SRFLinkLookupClient.m` |
| 地址变化时可能再次使用已保存 UID 查询 | `Session/SRFSession.m` 的 `recoverAddressThenRetryWithPassword:` |
| Bonjour、本地网络发现及本机网络地址检查 | `Networking/SRFLANDiscovery.m`、`SRFNetworkInfo.m`、`Info.plist` |
| 设备 token、可选密码存储在 Keychain，`AfterFirstUnlockThisDeviceOnly` | `Networking/SRFKeychain.m`、`Session/SRFSession.m` |
| 最近设备、收藏及最近通话组、音量、常亮和显示偏好本地存储 | `Models/SRFDeviceEndpoint.m`、`SRFTalkgroup.m`、`SRFFullscreenPreferences.m`、`Session/SRFSession.m` |
| “移除最近设备”只删除设备记录，不删除 Keychain | `Controllers/SRFConnectViewController.m` 调用 `SRFDeviceStore forget:` |
| 接收音频播放、频谱缓冲，未实现麦克风 PTT 或录音文件保存 | `Audio/SRFAudioPlayer.m`、`SRFSpectrumAnalyzer.m`；当前权限配置 |
| 收听判断包括 openSPOT3 与 openSPOT4 Pro | `Models/SRFLinkDevice.m` 的 `SRFDeviceModelSupportsWebAudio`。注意研究文档部分旧文案仅写 Pro，以当前代码为准；这不是各型号实机验收承诺 |
| 会话内最近通联和呼号 NSCache | `Session/SRFSession.m`、`Models/SRFCallsignInfo.m` |
| 可选相机读取条码；没有图像保存/上传路径 | `Controllers/SRFBarcodeScannerViewController.m` |
| 内嵌设备管理网页使用持久化 WebKit 数据存储；暂停并恢复原生会话 | `Controllers/SRFDeviceWebViewController.m` |
| 局域网 HTTP/WS 可不加密，不能写“所有连接端到端加密” | `Networking/SRFAuthClient.m`、`SRFWebSocketClient.m` |
| quickcall 可能发出短呼；区分链接回执与最近听到；BrandMeister 不承诺独立双时隙 | `Session/SRFSession.m`、`Controllers/SRFConsoleViewController.m`、项目能力研究文档 |
| 当前源码未发现广告 SDK、第三方分析 SDK 或开发者用户账号服务 | App 源码、项目依赖和网络地址核对；如版本新增 SDK 必须重新核对 |

支持入口使用本仓库 GitHub Issues。公开邮箱 `17class.developer@gmail.com` 用于隐私请求及非公开沟通。公开仓库 API 已核实 `private: false`、`has_issues: true`。GitHub Pages 已启用并可公开访问根网址。

2026-12-23 官网扩展至 10 种语言版本，包含独立的巴西葡萄牙语和欧洲葡萄牙语页面。App 的 `Resources/Localizable.xcstrings` 目前包含英语、简体中文和繁体中文。官网各语言首页均单独注明 App 的界面语言，支持页保留原有的沟通语言说明。

## 对外表述边界

- 不宣称本 App 是 SharkRF 官方产品，或所有可识别型号均完整支持。
- 不提供虚构 App Store 下载链接、价格、评分或用户评价。
- 营销图为现有 App 的简体中文演示截图；其控件可能与最终上架版本不同，已配说明。
- 不声称“一切数据都在本地”“所有数据都不收集”，不隐藏 UID 查询、第三方网络信息或公开 Issue 内容。
- 不声称卸载 App 或移除设备能删除 Keychain，不虚构不存在的“清除全部凭据”按钮。
- 不替 SharkRF、GitHub、Google 或无线电网络服务商承诺保留时长、法律地位或合同保护。相关服务可能独立处理信息，需要运营方在发布时复核。

## App Store Connect 提交前核对

1. 部署后匿名访问 10 种语言的 30 个页面，确认网址可用后再填入商店元数据。
2. 当前 App 源码未找到隐私政策网址入口，需在 App 内添加容易访问的链接。本次网站任务未改动 App。
3. 针对最终构建单独填写 App Privacy；代码不能证明 SharkRF UID 服务的日志保留方式，不应直接认定满足 Apple 的“不收集”定义。向服务方确认需要披露的数据类别及用途。
4. 当前 App 没有统一清除钥匙串凭据入口，政策已如实写明。后续如新增清除功能，同步更新全部语言的保留和删除说明。
5. 各语言采用相同段落结构与事实范围。App 功能、界面语言、最低系统、联系渠道或服务提供方变化时同步维护。

## 官方参考

- [Apple：版本信息字段](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information)
- [Apple：管理 App 隐私信息](https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/)
- [Apple：审核指南隐私部分](https://developer.apple.com/app-store/review/guidelines/#privacy)
- [Apple：App Privacy Details](https://developer.apple.com/app-store/app-privacy-details/)
- [GitHub：Pages 发布源配置与公开访问](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub 隐私声明](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
- [SharkRF 隐私政策](https://www.sharkrf.com/privacy-policy/)
- [Google 隐私政策](https://policies.google.com/privacy)

SharkRF 公开隐私政策主要说明其网站及商城，不足以确认 UID API 的具体日志保留行为。因此页面只披露观察到的请求和接收方，不将商城的保留期限套用于 UID 服务。
