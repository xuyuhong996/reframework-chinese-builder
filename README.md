# REFramework Chinese Builder

本仓库负责获取官方 REFramework 源码、注入汉化词库、构建并发布 GitHub 成品，跟随官方 Nightly（开发版）更新，让受支持游戏的玩家更方便地使用中文界面。

**[下载最新汉化包](https://github.com/xuyuhong996/reframework-chinese-builder/releases/latest)** · [查看历史版本](https://github.com/xuyuhong996/reframework-chinese-builder/releases) · [反馈未汉化内容](https://github.com/xuyuhong996/reframework-chinese-builder/issues)

整理词库、适配更新和维护自动构建都需要投入时间。如果这个项目帮到了你，欢迎点个 Star（收藏支持），也请把项目链接分享给身边的玩家、朋友或游戏社区。**制作不易，好东西值得让更多人知道。** 你的分享与反馈，就是项目继续维护的动力。

## 原项目与作者

REFramework 的原作者项目为 [praydog/REFramework](https://github.com/praydog/REFramework)。本仓库的自动构建会获取对应官方 Nightly 的源码提交，注入中文文本后生成发布包。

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

当前记录 **316 个**依赖 REFramework、且已有界面英文能由本前置词库匹配的设置模组。清单逐项维护名称、N 网原链接、核对来源／版本和词库范围。

**[查看模组名称、N 网链接、版本与汉化范围](docs/mod-support.md)** · [查看结构化记录](mod-support.json)

| 游戏 | 已记录的设置模组 | 词库状态 | 游戏内验证 |
| --- | --- | --- | --- |
| [怪物猎人：荒野](docs/mod-support.md#monsterhunterwilds) | 63 个 | 菜单与提示部分收录 | 待验证 |
| [街头霸王 6](docs/mod-support.md#streetfighter6) | 6 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 4 重制版](docs/mod-support.md#residentevil42023) | 26 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机：安魂曲](docs/mod-support.md#residentevilrequiem) | 16 个 | 菜单与提示部分收录 | 待验证 |
| [怪物猎人：崛起](docs/mod-support.md#monsterhunterrise) | 57 个 | 菜单与提示部分收录 | 待验证 |
| [龙之信条 2](docs/mod-support.md#dragonsdogma2) | 35 个 | 菜单与提示部分收录 | 待验证 |
| [鬼泣 5](docs/mod-support.md#devilmaycry5) | 9 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 2 重制版](docs/mod-support.md#residentevil22019) | 10 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 3 重制版](docs/mod-support.md#residentevil32020) | 4 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 8：村庄](docs/mod-support.md#residentevilvillage) | 4 个 | 菜单与提示部分收录 | 待验证 |
| [生化危机 7](docs/mod-support.md#residentevil7) | 13 个 | 菜单与提示部分收录 | 待验证 |
| [怪物猎人物语 3](docs/mod-support.md#monsterhunterstories3twistedreflection) | 28 个 | 菜单与提示部分收录 | 待验证 |
| [鬼武者：剑之道](docs/mod-support.md#onimushawayofthesword) | 37 个 | 菜单与提示部分收录 | 待验证 |
| [丧尸围城 豪华复刻版](docs/mod-support.md#deadrisingdeluxeremaster) | 7 个 | 菜单与提示部分收录 | 待验证 |
| [逆转裁判 456 王泥喜精选集](docs/mod-support.md#apollojusticeaceattorneytrilogy) | 1 个 | 菜单与提示部分收录 | 待验证 |
| [祇：女神之路](docs/mod-support.md#kunitsugamipathofthegoddess) | 0 个 | 待补充 | — |
| [鬼武者 2](docs/mod-support.md#onimusha2samuraisdestiny) | 0 个 | 待补充 | — |
| [流星洛克人 完美合集](docs/mod-support.md#megamanstarforcelegacycollection) | 0 个 | 待补充 | — |
| [经典回归 魔界村](docs/mod-support.md#ghostsngoblinsresurrection) | 0 个 | 待补充 | — |

“词库已收录”表示源码词库包含对应的部分界面文字或可复用的通用词条，**不表示整个 Mod 已完整汉化，也不表示当前发布包已包含本轮新增内容**。动态文字、作者自定义内容与绕过前置翻译的绘制内容可能保留原文；详细范围与来源见清单。

## 提交未汉化 Mod

无论是《怪物猎人：荒野》，还是 REFramework 支持的其他游戏，只要有 Mod 汉化需求，都欢迎在本仓库的 Issues 中反馈。请提供游戏名称、Mod 发布链接，并说明需要汉化的界面位置，最好附上截图。我会根据大家的反馈持续补充汉化库，让更多游戏的玩家用上中文界面。

## 获取成品

请从 **[最新汉化包](https://github.com/xuyuhong996/reframework-chinese-builder/releases/latest)** 页面下载 `REFramework-Nightly-编号.zip`。每个 Release（发布版本）仅上传汉化 ZIP 成品，保留历史版本下载；SHA256（文件校验值）可在附件旁或新发布的说明中查看。

最新版本请以页面的 **Latest（最新）** 标记为准，不要只看历史发布列表的第一条。

## 自动构建

GitHub Actions（自动工作流）计划每 15 分钟检查一次 [官方 Nightly 发布](https://github.com/praydog/REFramework-nightly/releases/latest)。发现新的 Nightly 标签后，使用 Windows Server 2022 和 Visual Studio 2022 构建环境拉取源码、注入汉化并创建 ZIP 发布。GitHub 的定时任务可能排队延迟，实际执行时间以 [运行记录](https://github.com/xuyuhong996/reframework-chinese-builder/actions/workflows/build-release.yml) 为准。

官方没有发布新版本时，检查成功后会跳过打包，这是正常行为。运行页面的摘要会显示官方标签、汉化发布和本次处理结果；需要重新构建时，维护者也可以手动运行工作流。手动运行时勾选“仅检查版本，不重新打包”，可以直接核对版本而不进行编译。

正式成品成功发布后，会立即调用“通知 N网同步”工作流，通知独立的私有发布项目检查最新成品。没有新成品、构建失败或仅生成测试包时不会通知。通知使用已有的 `NEXUS_PUBLISH_TOKEN`，只需要私有发布仓库的 Actions 读写权限；N网账户密钥和实际上传逻辑始终保存在私有发布项目中。通知成功只表示发布任务已接收，上传结果由私有项目回读核验，原有定时检查继续负责补漏。

通知失败后，可单独手动运行“通知 N网同步”，无需重新编译。版本标签留空会核对最新公开成品，默认勾选“仅联调通知和版本检查”，不会向 N网上传；需要正式补同步时取消该选项。通知标签仅用于追踪，发布端始终读取最新成品，迟到的旧通知不会要求回退。

自动构建会固定使用本次检测到的 Nightly 对应源码提交，并将同一编号用于包名和发布记录，避免构建期间官方更新导致编号与源码不一致。

### 云端持续检查

所有检查、构建与发布都在 GitHub 上运行，不依赖本机开机，也不使用个人服务器。原有定时检查继续保留；新增 `云端持续检查上游` 工作流，通过 GitHub 环境等待计时器等待 30 分钟，再核对官方与汉化版本并创建下一轮。定时事件和代码检查完成也可补启动该检查链。等待期间不占用运行机器；实际执行时仍受 GitHub 服务可用性和排队时间影响，30 分钟不是严格时限。

仓库的 `upstream-check` 环境必须配置 30 分钟等待计时器，无需人工审批。工作流会校验计时器；计时器缺失或时长不符时停止，避免意外连续运行。一分钟联调使用独立的 `upstream-check-probe` 环境，下一轮自动回到正式 30 分钟环境。停用此工作流可停止检查链。

发现落后且无运行中的构建时，只通知现有构建流程；构建端再次比较版本，避免并发检查导致重复编译。正式成品发布后仍使用原有通知链触发私有 N网发布仓库，N网密钥不进入本仓库。只读接口失败最多重试三次，派发请求不盲目重发；异常在 Actions 运行记录和摘要中报告。

汉化包使用官方 **Nightly 编号**：例如官方 `nightly-01424-…` 对应发布标题 `REFramework-Nightly-汉化-01424` 和附件 `REFramework-Nightly-01424.zip`。官方主仓库的稳定版使用 `v1.5.9.1` 这类编号，属于不同发布系列，不能直接用来判断汉化版是否落后。历史发布保留原名称。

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

成品保存在 `deliverables/`。ZIP 内仅包含 `dinput8.dll` 和 `赏口饭吃.jpg`，上游版权许可说明保留在 ZIP 注释中。构建记录及 SHA256 校验文件仅用于本地和构建流程内部核对，不作为发布或测试包的下载附件；自动构建的来源记录保留在工作流运行摘要中。本地构建不自动上传；自动发包由当前仓库的 GitHub Actions 完成。

## 下载趋势

![汉化包累计下载趋势](assets/downloads.svg)

下载计数使用独立的五分钟检查链，查询 GitHub 汉化 ZIP 包的累计下载次数；有变化时更新图表，同一天保留最后一次采样，显示最近 90 天的趋势。不包含校验文件、网盘下载，也不代表独立用户数。图表显示实际写入的更新时间（北京时间）；计数不变时避免反复提交，至少每小时记录一次采样时间，跨日会新增当天的数据点。过去缺少采样的下载趋势无法补回。

仓库的 `download-count` 环境需配置 5 分钟等待计时器，无需人工审批。每轮采样后会创建下一轮检查，等待期间不占用运行机器。每小时定时任务和原有的 30 分钟上游检查链负责补启动；后者在计数超过 5 分钟未更新且没有排队或运行中的统计任务时补派发。上游版本查询失败不阻塞此检查，手动停用统计工作流后不会自动恢复。GitHub 接口、任务排队和图片缓存仍可能延迟显示，打开的 README 页面也需要刷新后才能看到最新数值，五分钟不是严格时限。

统计保留已记录历史包的最后下载计数，即使旧附件被删除也不会丢失这些记录。日期按北京时间显示，完整记录可查看 [下载数据](assets/download-history.json)。
