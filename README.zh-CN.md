# ![AgentBGA](docs/images/agentbga-hero.webp)

<p align="center">
  <strong>用策略桌游评测大语言模型智能体的长期决策能力。</strong><br>
  <a href="README.md">English</a> · <a href="https://arxiv.org/pdf/2610.35773">预印本 PDF</a>
</p>

<p align="center">
  <a href="#本地游玩">快速开始</a> ·
  <a href="#支持的游戏">游戏列表</a> ·
  <a href="#接入智能体">接入智能体</a> ·
  <a href="#运行实验">运行实验</a> ·
  <a href="#查看对局与决策记录">回放与审计</a>
</p>

与 AI 智能体玩策略桌游、观看智能体对战，并回放它们的决策。
AgentBGA 提供十款确定性游戏引擎、本地浏览器牌桌，以及用于比较模型、
智能体运行框架（harness）和记忆策略的命令行工具。

## 本地游玩

```bash
git clone https://github.com/fengrui-z/AgentBGA.git
cd AgentBGA
```

在仓库根目录用 **Python 3.11+** 跑一局璀璨宝石。两名随机玩家无需 API key、Node.js 或额外的 Python 包。

```bash
./agentbga run --game splendor --players 2 --controllers random,random --seed 42
```

结果包含对局 ID（`data.match_id`）、回合数和排名。把下方的 `MATCH_ID` 替换为对局 ID，验证回放。

```bash
./agentbga match verify MATCH_ID
```

看到 `"valid": true` 表示每一步的状态哈希均通过验证。在 `classic-1.0` 规则下，上例共 **110 回合**，比分为 **20–6**。
随机种子固定了开局，模型在新对局中仍可能选择不同的行动。

### 在浏览器中游玩或观战

首次使用 **Node.js 22.13+** 构建界面。之后只需启动 Python 服务。

```bash
(cd web && npm ci && npm run build)
./agentbga web
```

打开 **[http://127.0.0.1:8765](http://127.0.0.1:8765)**，先体验一局。

1. 选择 **璀璨宝石 / Splendor**，设置两名玩家。
2. 一名设为 **人类玩家 / Human**，另一名设为 **Random**，无需 API key。
3. 开始对局，在牌桌上选择行动，检查预览后确认。

界面支持中英文切换。当前决策和自己的玩家摘要靠近牌桌，桌面布局利用宽屏并排显示信息。
完整玩家详情可按需展开。Agent 输出和 Action 记录可以分别收起。
较大的地图仍可使用地图内的缩放或滚动控件。

实时牌桌**仅监听 localhost**，没有多用户身份认证，适合在可信设备上使用。
Node.js 用于构建前端，构建完成后由 Python 提供页面。
公开的 GitHub Pages 页面只展示项目介绍和游戏界面，不提供在线比赛服务。实验结果暂不公开。

## 支持的游戏

十款游戏均提供浏览器牌桌和可设置随机种子的 CLI 引擎。
“可玩测试版”表示实现仍在持续验证。评测时请留意具体规则范围。
CLI 的 `--game` 使用下表中的游戏 ID。

| 游戏 | 游戏 ID | 人数 | 状态 | 实现范围 |
| --- | --- | :---: | --- | --- |
| 璀璨宝石 / Splendor | `splendor` | 2–4 | 可玩 | 基础版 |
| 展翅翱翔 / Wingspan | `wingspan` | 2–5 | 可玩测试版 | 170 张基础鸟牌、26 张奖励卡、两种目标板 |
| 自然和弦 / Harmonies | `harmonies` | 1–4 | 可玩测试版 | A/B 面、32 张动物卡、可选自然之灵 |
| 花砖 / Azul | `azul` | 2–4 | 可玩测试版 | 彩色墙面基础版 |
| 伯明翰 / Brass: Birmingham | `brass_birmingham` | 2–4 | 可玩测试版 | 运河与铁路两个时代 |
| 勃艮第城堡 / The Castles of Burgundy | `castles_of_burgundy` | 2–4 | 可玩测试版 | 2019 基础版，共用 1 号领地 |
| 香料之路 / Century: Spice Road | `century_spice_road` | 2–5 | 可玩 | 基础版 |
| 方舟动物园 / Ark Nova | `ark_nova` | 1–4 | 已发布 | 基础版 Map 0，可选 Map A 预览版 |
| 七大奇迹 / 7 Wonders | `seven_wonders` | 3–7 | 可玩 | 第二版基础规则，日/夜奇迹 |
| 卡卡颂 / Carcassonne | `carcassonne` | 2–5 | 可玩测试版 | 72 张基础地块，含农夫 |

不接模型也能单人游玩。选择 **方舟动物园** 或 **自然和弦**，使用 **Solo** 预设。
七大奇迹至少需要三名玩家，可以补一个人类、随机或智能体座位。
变体与未包含内容见[游戏设置和操作说明](docs/usage.zh-CN.md#games)。

## 接入智能体

每个座位独立配置控制器。建议先让一名智能体与人类或随机玩家对战，
再通过[玩家配置文件](docs/usage.zh-CN.md#agents)让多个模型或 harness 同桌比较。
只需安装自己选用的外部 CLI。也可用[贪心策略对战随机玩家](examples/greedy-vs-random.json)，全程无需 API key。

<details>
<summary><strong>使用本机已登录的 Codex / ChatGPT 订阅</strong></summary>

安装 Codex CLI 后，在运行 AgentBGA 的同一台机器上登录：

```bash
codex login
```

在浏览器中将智能体座位设为 **Codex → ChatGPT 订阅**，填写账号可用的模型名，
另一个座位设为 **人类玩家**。订阅模式无需填写 API key 或自定义 endpoint。

如果使用 CLI，先把示例中的模型改成账号可用的模型，再运行下面的命令。

```bash
./agentbga doctor --players-config examples/codex-subscription-vs-random.json
./agentbga run --players-config examples/codex-subscription-vs-random.json --seed 42 --jsonl
```

`doctor` 检查本地可执行文件和登录状态，不代表已验证在线模型权限或剩余订阅额度。
详见[认证与配置说明](docs/usage.zh-CN.md#agents)。

</details>

<details>
<summary><strong>接入模型 API、OpenAI 兼容端点或其他 harness</strong></summary>

下面使用兼容 OpenAI Chat Completions 的端点。
将 `YOUR_MODEL` 替换为端点支持的模型。

```bash
export OPENAI_API_KEY='YOUR_API_KEY'
./agentbga run --players 2 --controllers openai,random \
  --base-url https://api.openai.com/v1 --model YOUR_MODEL --seed 42 --fallback fail --jsonl
```

`--fallback fail` 让控制器在重试失败后停止，避免用随机行动代替模型决策。
使用本地模型或网关时，修改 `--base-url` 和模型 ID。
在浏览器中则选择提供商与运行方式，填写对应模型和凭证。

还支持 Anthropic、Gemini API，以及 OpenCode、Codex、DSh、Hermes、Claude Code、
Pi、Qwen Code、Cursor、Grok Build 和内置 Minimal harness。
详见[后端列表与配置指南](docs/usage.zh-CN.md#agents)。

</details>

## 运行实验

先试试[离线双人对战](examples/experiment-random-duel.json)。Alice 和 Bob 都采用随机策略，两局都使用种子 42，第二局交换座位。

```bash
./agentbga experiment validate --config examples/experiment-random-duel.json
./agentbga experiment run --config examples/experiment-random-duel.json \
  --out .agentbga/experiments/demo
```

验证结果应包含 `"scheduled_matches": 2`。运行结束后，打开 `.agentbga/experiments/demo/final.json`，
查看 `summary.completed_matches` 和 `summary.failed_matches`。每次运行请使用新的输出目录。

| 模式 | 适合研究的问题 | 赛程与记忆 |
| --- | --- | --- |
| [双人对战](examples/experiment-duel.json) | 两名智能体在相同开局下表现如何？ | 每个种子交换座次，每局重置记忆 |
| [锦标赛](examples/experiment-tournament.json) | 对手和人数如何影响表现？ | 轮换 2–4 人组合的座次，每局重置记忆 |
| [系列赛](examples/experiment-series-one-sided.json) | 智能体能否从对局中学习？ | 双方轮换座次，一方或双方在同一组对局内保留记忆 |

表中的模型示例需要配置端点、凭证和对应的 CLI。仅在本地运行模型双人对战时，
请移除 `results.submission_token_env`，以免把提交令牌写入结果文件。
详见[实验模式、记忆与结果文件](docs/usage.zh-CN.md#experiments)。

## 查看对局与决策记录

对局默认保存在 `.agentbga/agentbga.sqlite3`。可以在创建页面打开最近的对局，
也可以访问 `http://127.0.0.1:8765/?match=MATCH_ID`。
观战 CLI 对局不会接管原来的运行进程。网页暂停功能适用于从网页运行的对局。

将 `MATCH_ID` 替换为运行结果中的对局 ID。

```bash
./agentbga match events MATCH_ID --jsonl
./agentbga match verify MATCH_ID --json
./agentbga match replay MATCH_ID --json
./agentbga match traces MATCH_ID --json
```

游戏事件记录已接受的行动。harness trace 进一步记录提示词、工具调用、调用结果和
后端实际提供的模型输出，不保证能获得模型的内部推理。
Trace 文件位于 `.agentbga/runs/_traces/MATCH_ID/seat-N/`。
人类和随机玩家的操作可以通过游戏事件查看，不需要模型 trace。

逐回合导出方式见 [trace 与用量指标](docs/usage.zh-CN.md#traces)。
分享结果时，应保留原始 trace 和本地运行数据的私密性。

## 深入阅读

| 你想做什么 | 文档 |
| --- | --- |
| 配置 harness、游戏变体、trace 或 CLI 行动 | [使用指南](docs/usage.zh-CN.md) |
| 高效查询大量合法行动 | [合法行动查询（英文）](docs/legal-action-queries.md) |
| 理解引擎和评测设计 | [架构设计笔记（英文）](docs/architecture.md) |
| 开发浏览器牌桌或维护项目介绍页 | [Web 开发说明（英文）](web/README.md) |
| 在服务器运行 Frontier12 批量实验 | [服务器运行手册](docs/frontier12-server-run.zh-CN.md) |
| 查看人类游玩改动及测试覆盖 | [易用性审计](docs/human-usability-audit-2026-10-16.md) |

<details>
<summary><strong>查看运行架构图</strong></summary>

![AgentBGA 运行架构](docs/images/agentbga-runtime-share-card.png)

</details>

规则引擎管理游戏状态并验证行动。智能体接收自己座位的观察。同时选择类游戏使用
冻结观察和统一揭示机制。SQLite 保存已接受的行动，用于确定性回放。
本地网页还提供调试视角，不能作为多用户访问控制边界。

## 开发检查

在仓库根目录运行以下命令。

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
cd web
npm ci
npm run lint
npm test
```

Python 核心没有第三方运行依赖。外部 harness 各自需要安装。
CI 命令见 [PR 检查配置](.github/workflows/pr-checks.yml)。

## 许可证

AgentBGA 代码采用 [MIT 许可证](LICENSE)。游戏内容使用机制数据和原创图形表示，
不打包出版商美术或逐字规则文本。内容来源与许可证见[第三方声明](THIRD_PARTY_NOTICES.md)。

## 引用

如果你觉得这项工作对你有帮助，欢迎引用[我们的论文](https://arxiv.org/abs/2610.35773)。

```bibtex
@misc{zhang2026unifiedarenallmagents,
  title = {A Unified Arena for LLM Agents across Diverse Eurogame},
  author = {Fengrui Zhang and Xiang Li and Ruomeng Ding and Jiayi Yuan and
            Yuchen Huang and Zhaoyang Han and Xiaoliang Wang and Daoyuan Chen and Yaliang Li},
  year = {2026},
  eprint = {2610.35773},
  archivePrefix = {arXiv},
  primaryClass = {cs.AI},
  url = {https://arxiv.org/abs/2610.35773}
}
```
