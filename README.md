# REFramework Chinese Builder

本仓库负责获取官方 REFramework 源码、注入汉化词库、构建并发布 GitHub 成品，跟随官方 Nightly（开发版）更新，让受支持游戏的玩家更方便地使用中文界面。

**[下载最新汉化包](https://github.com/xuyuhong996/reframework-chinese-builder/releases/latest)** · [查看历史版本](https://github.com/xuyuhong996/reframework-chinese-builder/releases) · [反馈未汉化内容](https://github.com/xuyuhong996/reframework-chinese-builder/issues)

整理词库、适配更新和维护自动构建都需要投入时间。如果这个项目帮到了你，欢迎点个 Star（收藏支持），也请把项目链接分享给身边的玩家、朋友或游戏社区。**制作不易，好东西值得让更多人知道。** 你的分享与反馈，就是项目继续维护的动力。

## 原项目与作者

本汉化版跟随官方 Nightly（开发版）项目 [praydog/REFramework-nightly](https://github.com/praydog/REFramework-nightly) 更新。构建时，系统根据 Nightly 发布标签从源码仓库 [praydog/REFramework](https://github.com/praydog/REFramework) 获取对应版本的源码，注入汉化词库后打包。

本仓库是独立的汉化构建与发布项目，**不是 REFramework 原作者的官方仓库，也不代表原作者提供支持或兼容性保证**。REFramework 本体的源码、更新与技术问题请以原作者仓库为准。

## 使用范围说明

本项目基于官方 REFramework 源码注入汉化库后构建。官方新版框架已支持多款游戏，因此本汉化版原则上也保留对应版本的多游戏支持能力，**不仅限于《怪物猎人：荒野》**。

目前作者**已在《怪物猎人：荒野》和《怪物猎人：崛起》中实际使用过**，其他游戏尚未逐一验证。实际兼容范围以对应官方版本为准。

**[官方列出的支持游戏](https://github.com/praydog/REFramework#supported-games)（共 19 款）：**

| 游戏 | 官方英文名称 |
| --- | --- |
| 生化危机 2 重制版 | Resident Evil 2 |
| 生化危机 3 重制版 | Resident Evil 3 |
| 生化危机 4 重制版 | Resident Evil 4 |
| 生化危机 7 | Resident Evil 7 |
| 生化危机 8：村庄 | Resident Evil Village |
| 生化危机：安魂曲 | Resident Evil Requiem |
| 鬼泣 5 | Devil May Cry 5 |
| 街头霸王 6 | Street Fighter 6 |
| 怪物猎人：崛起 | Monster Hunter Rise |
| 怪物猎人：荒野 | Monster Hunter Wilds |
| 怪物猎人物语 3 | Monster Hunter Stories 3 |
| 龙之信条 2 | Dragon's Dogma 2 |
| 丧尸围城 豪华复刻版 | Dead Rising Deluxe Remaster |
| 经典回归 魔界村 | Ghosts 'n Goblins Resurrection |
| 逆转裁判 456 王泥喜精选集 | Apollo Justice: Ace Attorney Trilogy |
| 祇：女神之路 | Kunitsu-Gami: Path of the Goddess |
| 鬼武者 2 | Onimusha 2: Samurai's Destiny |
| 鬼武者：剑之道 | Onimusha: Way of the Sword |
| 流星洛克人 完美合集 | Mega Man Star Force Legacy Collection |

## 已收录汉化库的 Mod

当前记录 **581 个**依赖 REFramework、且已有界面英文能由本前置词库匹配的设置模组。清单逐项维护名称、原作者发布链接、核对来源／版本和词库范围。

**[查看模组来源、名称、版本与汉化范围](docs/mod-support.md)** · [查看结构化记录](mod-support.json)

| 游戏 | 已记录的设置模组 | 词库状态 | 游戏内验证 |
| --- | --- | --- | --- |
| [怪物猎人：荒野](docs/mod-support.md#monsterhunterwilds) | 83 个 | 菜单与提示部分收录 | 待验证 |
| [街头霸王 6](docs/mod-support.md#streetfighter6) | 22 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 4 重制版](docs/mod-support.md#residentevil42023) | 42 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机：安魂曲](docs/mod-support.md#residentevilrequiem) | 35 个 | 菜单与提示部分收录 | 待验证 |
| [怪物猎人：崛起](docs/mod-support.md#monsterhunterrise) | 75 个 | 菜单与提示部分收录 | 待验证 |
| [龙之信条 2](docs/mod-support.md#dragonsdogma2) | 54 个 | 菜单与提示部分收录 | 待验证 |
| [鬼泣 5](docs/mod-support.md#devilmaycry5) | 25 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 2 重制版](docs/mod-support.md#residentevil22019) | 28 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 3 重制版](docs/mod-support.md#residentevil32020) | 21 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 8：村庄](docs/mod-support.md#residentevilvillage) | 21 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 7](docs/mod-support.md#residentevil7) | 31 个 | 菜单与提示部分收录 | 待验证 |
| [怪物猎人物语 3](docs/mod-support.md#monsterhunterstories3twistedreflection) | 39 个 | 菜单与提示部分收录 | 待验证 |
| [鬼武者：剑之道](docs/mod-support.md#onimushawayofthesword) | 54 个 | 菜单与提示部分收录 | 待验证 |
| [丧尸围城 豪华复刻版](docs/mod-support.md#deadrisingdeluxeremaster) | 23 个 | 菜单与提示部分收录 | 待验证 |
| [识质存在](docs/mod-support.md#pragmata) | 17 个 | 菜单与提示部分收录 | 待验证 |
| [逆转裁判 456 王泥喜精选集](docs/mod-support.md#apollojusticeaceattorneytrilogy) | 3 个 | 菜单与提示部分收录 | 待验证 |
| [祇：女神之路](docs/mod-support.md#kunitsugamipathofthegoddess) | 1 个 | 菜单与提示部分收录 | 待验证 |
| [鬼武者 2](docs/mod-support.md#onimusha2samuraisdestiny) | 2 个 | 菜单与提示部分收录 | 待验证 |
| [流星洛克人 完美合集](docs/mod-support.md#megamanstarforcelegacycollection) | 2 个 | 菜单与提示部分收录 | 待验证 |
| [经典回归 魔界村](docs/mod-support.md#ghostsngoblinsresurrection) | 3 个 | 菜单与提示部分收录 | 待验证 |

“词库已收录”表示源码词库包含对应的部分界面文字或可复用的通用词条，**不表示整个 Mod 已完整汉化，也不表示当前发布包已包含本轮新增内容**。动态文字、作者自定义内容与绕过前置翻译的绘制内容可能保留原文；详细范围与来源见清单。

## 提交未汉化 Mod

无论是《怪物猎人：荒野》，还是 REFramework 支持的其他游戏，只要有 Mod 汉化需求，都欢迎在本仓库的 Issues 中反馈。请提供游戏名称、Mod 发布链接，并说明需要汉化的界面位置，最好附上截图。我会根据大家的反馈持续补充汉化库，让更多游戏的玩家用上中文界面。

## 获取成品

请从 **[最新汉化包](https://github.com/xuyuhong996/reframework-chinese-builder/releases/latest)** 页面下载 `REFramework-Nightly-编号.zip`。每个 Release（发布版本）仅上传汉化 ZIP 成品，保留历史版本下载；SHA256（文件校验值）可在附件旁或新发布的说明中查看。

最新版本请以页面的 **Latest（最新）** 标记为准，不要只看历史发布列表的第一条。

汉化版会跟随 [REFramework 官方 Nightly（开发版）](https://github.com/praydog/REFramework-nightly/releases/latest) 自动更新。压缩包文件名中的编号对应官方 Nightly 编号，与稳定版的版本号不能直接比较。

## 打赏支持

如果这个项目对你有帮助，欢迎通过微信打赏支持维护。

**感谢每一位打赏支持的大佬！您的支持是持续维护的动力，给您磕头啦！**

<p>
  <img src="assets/wechat-reward-qr.jpg" alt="微信收款二维码" width="320" align="middle">
  &nbsp;&nbsp;
  <a href="https://p.qqan.com/up/2023-6/16867938501951795.gif" title="查看动图原始来源"><img src="assets/support-kowtow.gif" alt="跪地磕头，感谢支持" width="336" align="middle"></a>
</p>

## 本地构建

需要 Python 3.13、Git、CMake 和 Visual Studio 2022 的 C++ 桌面开发工具。在开发者 PowerShell 中运行：

```powershell
python build_chinese.py
```

成品保存在 `deliverables/`。压缩包内包含 `dinput8.dll` 和 `赏口饭吃.jpg`，上游版权许可说明保留在压缩包注释中。

## 下载趋势

![汉化包累计下载趋势](assets/downloads.svg)

图表展示最近 90 天 GitHub 汉化包的累计下载次数，按北京时间统计。数据不含网盘下载，同一人多次下载会重复计数。[查看完整下载记录](assets/download-history.json)
