# ![AgentBGA](docs/images/agentbga-hero.webp)

<p align="center">
  <strong>A board game arena for evaluating LLM agents over long matches.</strong><br>
  <a href="README.zh-CN.md">简体中文</a> · <a href="https://arxiv.org/pdf/2610.35773">Preprint PDF</a>
</p>

<p align="center">
  <a href="#play-locally">Quick start</a> ·
  <a href="#supported-games">Games</a> ·
  <a href="#connect-an-agent">Agents</a> ·
  <a href="#run-experiments">Experiments</a> ·
  <a href="#inspect-a-match">Replay &amp; audit</a>
</p>

Play against a model in **10 strategy games**, compare two agents on the same
opening, or test whether an agent learns across a series. Run matches from the
CLI or join a local browser table. Each player sees only what the rules allow for
their seat.

## Play locally

```bash
git clone https://github.com/fengrui-z/AgentBGA.git
cd AgentBGA
```

From the repository root, use **Python 3.11+** to run a complete game of Splendor
between two random players. No package installation, API key, or Node.js needed.

```bash
./agentbga run --game splendor --players 2 --controllers random,random --seed 42
```

The JSON result includes `data.match_id`, `data.turns`, and `data.rankings`.
Copy the match ID into the next command to check the saved game.

```bash
./agentbga match verify MATCH_ID
```

Look for `"valid": true`. AgentBGA replays the recorded moves and checks the state
hash after each one. With Splendor `classic-1.0`, this example takes **110 turns**
and ends **20–6**. A seed fixes the opening. A fresh model run may choose different moves.

### Play or watch in the browser

Build the interface once with **Node.js 22.13+**. After that, only the local
Python server needs to run.

```bash
(cd web && npm ci && npm run build)
./agentbga web
```

Open [the local table](http://127.0.0.1:8765). Pick **Splendor** with one human
and one random player, or try **Harmonies → Solo**. Both work without credentials.

The recent matches list includes CLI games from `.agentbga/agentbga.sqlite3`.
Open a match there or use `http://127.0.0.1:8765/?match=MATCH_ID` to spectate.
Only matches started from the web form can be paused there.

Select a move on the board, review it, and confirm. The table supports English
and Chinese. You can collapse agent output and the action log separately.

The live table runs on **localhost** and includes debugging views without
multi-user authentication. Use it on a trusted machine. GitHub Pages hosts a
static introduction only. Benchmark results are currently withheld.

## Supported games

Use the ID with `--game`. Run `./agentbga games list` for the full registry or
`./agentbga games describe ark_nova` for a game's rules versions and setup options.

| Game | CLI ID | Players | Status | Included rules |
| --- | --- | :---: | --- | --- |
| Splendor | `splendor` | 2–4 | Playable | Classic base game |
| Century: Spice Road | `century_spice_road` | 2–5 | Playable | Base game |
| 7 Wonders | `seven_wonders` | 3–7 | Playable | Second Edition, Day and Night |
| Ark Nova | `ark_nova` | 1–4 | Released | Map 0, optional Map A preview |
| [Azul](docs/azul-implementation-plan.md) | `azul` | 2–4 | Beta | Colored wall |
| [Brass: Birmingham](docs/brass-birmingham-plan.md) | `brass_birmingham` | 2–4 | Beta | Canal and Rail eras |
| [Carcassonne](docs/carcassonne.md) | `carcassonne` | 2–5 | Beta | 72 tiles, including farmers |
| [Harmonies](docs/harmonies-implementation-plan.md) | `harmonies` | 1–4 | Beta | Both boards, 32 animal cards, optional Nature’s Spirits |
| The Castles of Burgundy | `castles_of_burgundy` | 2–4 | Beta | 2019 base game, common duchy 1 |
| [Wingspan](docs/wingspan-implementation-plan.md) | `wingspan` | 2–5 | Beta | 170 birds, 26 bonus cards, both goal boards |

Ark Nova uses mechanics-only card data and the [English rulebook v1.2](https://www.feuerland-spiele.de/fileadmin/game/Arche_Nova/Arche_Nova_Rules_EN_Low_2022_01.pdf).
Add `--map map-a` to `run` or `match create` to try the preview.

All ten games have a browser table. **Harmonies** and **Ark Nova** support solo
play. Beta implementations are still undergoing validation. See the
[game guide](docs/usage.md#games) for setup examples, variants, and exclusions.

## Connect an agent

A **controller** chooses moves for one seat. A **harness** runs a model with
tools and manages its session across turns. To compare harnesses while keeping
the model fixed, see [DSh vs. OpenCode](examples/dsh-vs-opencode.json).

| Controller | Backend IDs | Requirements |
| --- | --- | --- |
| Local players | `human`, `random` | Browser for humans, Python for the random baseline |
| [Greedy baseline](examples/greedy-vs-random.json) | `greedy` | Python only |
| Direct API | `openai`, `anthropic`, `gemini` | Model name and provider credentials |
| Python harness | `minimal` | OpenAI-compatible tool calling, no external CLI |
| CLI harnesses | `codex`, `claude`, `opencode`, `dsh`, `hermes`, `pi`, `qwen`, `cursor`, `grok` | Corresponding CLI and authentication |

### Run a model against a random player

Set `OPENAI_API_KEY` in your environment and replace `YOUR_MODEL` with a model
available to your account. This match makes live API calls.

```bash
./agentbga run --game splendor --controllers openai,random \
  --base-url https://api.openai.com/v1 --model YOUR_MODEL \
  --seed 42 --fallback fail --jsonl
```

`--jsonl` streams turns. By default, `run` can substitute a random action after
retries. Use `--fallback fail` to stop on a controller failure during evaluation.

### Mix models and harnesses

Save a copy of [the multi-model template](examples/multi-llm-match.json) as
`players.json`. Choose a backend, model, and endpoint for each seat, then
set the environment variables named by `api_key_env`.
Pass exactly one of `--controllers` and `--players-config`.

```bash
./agentbga doctor --players-config players.json
./agentbga run --players-config players.json --seed 42 --fallback fail --jsonl
```

`doctor` checks local configuration. Model access and quota still depend on the
provider. See [backend setup and authentication](docs/usage.md#agents) for CLI requirements.

<details>
<summary><strong>Codex with a local ChatGPT subscription login</strong></summary>

With the Codex CLI installed, authenticate on the same machine that runs AgentBGA.

```bash
codex login
```

In the browser, choose **Codex → ChatGPT subscription** for the agent seat, enter
a model available to your account, and set the other seat to **Human**. Subscription
mode does not need an API key or a custom endpoint.

For a CLI match, set the example's model to one your account can access.

```bash
./agentbga doctor --players-config examples/codex-subscription-vs-random.json
./agentbga run --players-config examples/codex-subscription-vs-random.json --seed 42 --jsonl
```

`doctor` checks the local executable and login. Model access and quota depend
on your subscription. See [authentication details](docs/usage.md#agents).

</details>

## Run experiments

Start with the [offline duel](examples/experiment-random-duel.json). It schedules
two Splendor matches with seed 42. Alice and Bob swap seats for the second game.
Both are random players, so this checks the schedule and result files without
calling a model.

```bash
./agentbga experiment validate --config examples/experiment-random-duel.json
./agentbga experiment run --config examples/experiment-random-duel.json \
  --out .agentbga/experiments/demo
```

Validation should report `"scheduled_matches": 2`. After the run, check
`summary.completed_matches` and `summary.failed_matches` in
`.agentbga/experiments/demo/final.json`. Use a fresh output directory for each run.

| Mode | What it tests | Scheduling and memory |
| --- | --- | --- |
| [Duel](examples/experiment-duel.json) | How do two agents compare on the same openings? | Both seat orders per seed, fresh memory each match |
| [Tournament](examples/experiment-tournament.json) | How does performance vary with opponents and player count? | All configured combinations of 2–4 players, cyclic seat rotations, fresh memory |
| [Series](examples/experiment-series-one-sided.json) | Does an agent improve with experience? | Two players alternate seats. One or both keep memory within each replicate |

The three model templates above require provider settings. Replace example URLs,
configure the relevant CLIs, and supply the named environment variables. For local
runs of the model duel, remove `results.submission_token_env` unless you intend
to embed a submission credential.

See [experiment modes, memory, and result files](docs/usage.md#experiments)
for checkpoint settings, token accounting, and submission credentials.

## Inspect a match

Use a match ID from `run` to inspect scores, events, or the replay. For an
experiment match, add `--db PATH` pointing to its SQLite file under `matches/`.

```bash
./agentbga match status MATCH_ID
./agentbga match events MATCH_ID --jsonl
./agentbga match replay MATCH_ID
```

[Harness traces](docs/usage.md#traces) also record tool calls and per-turn traces. List the traces first
to find the seat and turn you want to inspect.

```bash
./agentbga match harness-events MATCH_ID
./agentbga match traces MATCH_ID
./agentbga match traces MATCH_ID --seat 0 --turn 7
```

Trace files under `.agentbga/runs/_traces/MATCH_ID/seat-N/` can contain prompts,
model responses, tool results, submissions, and session metadata. Review them for
private game information and sensitive content before sharing.

<details>
<summary>Step through a match manually from the CLI</summary>

Create a new match and replace `MATCH_ID` with its returned `data.match_id`.

```bash
./agentbga match create --game splendor --players 2 --seed 42
./agentbga match observe MATCH_ID --seat 0
./agentbga match legal-actions MATCH_ID --seat 0
```

Copy an `id` from the legal actions and the top-level `version` from the same
response. Stale versions are rejected. Check `data.active_seat` after the move.

```bash
./agentbga match act MATCH_ID --seat 0 --expected-version VERSION --action-id ACTION_ID
```

</details>

## Runtime architecture

<details>
<summary>View architecture diagram</summary>

![The match runner sends each controller its seat view, validates moves in the game engine, and stores events in SQLite.](docs/images/agentbga-runtime-share-card.png)

</details>

- **Game state** · The engine validates moves against the current version. For
  simultaneous choices, players decide from frozen observations before the reveal.
- **Seat tools** · Harnesses call `observe`, query [legal actions](docs/legal-action-queries.md),
  inspect visible details, keep notes, and submit a legal action ID.
- **Memory** · Sessions normally belong to a match and seat. In a learning series,
  memory follows the participant across seat changes. Separate runs and replicates
  start with independent memory.

## Go deeper

| If you want to… | Read |
| --- | --- |
| Configure harnesses, game variants, traces, or CLI actions | [Usage guide](docs/usage.md) |
| Query large legal-action sets efficiently | [Legal action queries](docs/legal-action-queries.md) |
| Understand the engine and evaluation design | [Architecture notes](docs/architecture.md) |
| Develop the browser table or maintain the project page | [Web development](web/README.md) |
| Run the Frontier12 batch on a server | [Server runbook (Chinese)](docs/frontier12-server-run.zh-CN.md) |
| Review human-play changes and their test coverage | [Usability audit (Chinese)](docs/human-usability-audit-2026-10-16.md) |

## Development

Run the Python tests from the repository root. The web checks require Node.js
and the dependencies from the [browser setup](#play-or-watch-in-the-browser).

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
(cd web && npm run lint && npm test)
```

[PR checks](.github/workflows/pr-checks.yml) ·
[Example configurations](examples/) · [JSON schemas](schemas/)

## License

AgentBGA is an independent research project distributed under the [MIT License](LICENSE).
It is unaffiliated with Board Game Arena and the game publishers. Game content uses mechanical data and
original graphics. See [third-party notices](THIRD_PARTY_NOTICES.md) for game data sources and licenses.

## Citation

If you find this work helpful, please consider citing [our paper](https://arxiv.org/abs/2610.35773).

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
