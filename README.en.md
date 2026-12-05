<p align="center">
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-2ea44f.svg"></a>
  <a href="VERSION"><img alt="Version: v0.15.3" src="https://img.shields.io/badge/version-v0.15.3-blue.svg"></a>
  <a href="#four-public-entries"><img alt="4 public entries" src="https://img.shields.io/badge/public%20entries-4-6f42c1.svg"></a>
  <a href="#installation"><img alt="Works with Agent Skills" src="https://img.shields.io/badge/works%20with-Agent%20Skills-0969da.svg"></a>
  <a href="#cross-model-review-with-grok-codex-and-claude"><img alt="Providers: Grok · Codex · Claude" src="https://img.shields.io/badge/providers-Grok%20%7C%20Codex%20%7C%20Claude-111111.svg"></a>
  <a href="CONTRIBUTING.md"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg"></a>
</p>

<h1 align="center">RW Research Skill</h1>

<p align="center"><strong>Break academic research into verifiable, handoff-ready agent steps with evidence gates.</strong></p>

<p align="center">Research Question &rarr; Literature &rarr; Evidence &rarr; Study Design &rarr; Writing &rarr; Audit &rarr; Submission</p>

<p align="center">
  <strong>English</strong> · <a href="README.md">中文说明</a> ·
  <a href="#installation">Install</a> ·
  <a href="#four-public-entries">4 Entries</a> ·
  <a href="#cross-model-review-with-grok-codex-and-claude">Grok &amp; Cross-Model Review</a> ·
  <a href="#verification-and-tests">Verification</a>
</p>

---

**RW Research Skill** is created and maintained by [Roland Wayne](https://imroland.com/builders/) ([`@rwayne`](https://x.com/rwayne)).

Current release: `v0.15.3` (Apache-2.0). The repository packages **22 modular research skills** (**4 public entries** and **18 internal modules**) backed by **674 knowledge atoms**, **225 axioms**, **192 cases and counterexamples**, **340 behavior contracts**, and a deterministic CI test suite.

When AI tools speed up literature search and drafting, multi-round projects still fail on provenance: which batch of sources was used, which claims were confirmed, and whether quoted evidence actually supports a sentence. RW Research Skill attaches explicit source requirements, stop conditions, and human checkpoints to each stage.

## Four Public Entries

Users interact with 4 entry points; each entry routes internally to the specialized modules listed in [`manifest.json`](manifest.json).

| Entry Skill | Scope |
| --- | --- |
| `rw-research-router` | Learning baseline, research questions, literature discovery, search strategies, novelty screening, project state (`rw-research-passport`), and tool handoff |
| `rw-paper-extractor` | PDF workspace indexing, figure/table extraction, staged reading, evidence maps, citation audit, and claim verification |
| `rw-research-referee` | Review methods, study design checks, research data/material provenance, statistical reporting audit, and peer review |
| `rw-phd-write` | Evidence-grounded academic writing, author voice preservation, targeted revision patches, reviewer responses, and journal submission packages |

All 22 skills remain directly addressable for compatibility. See [docs/skill-link-map.md](docs/skill-link-map.md) for the full dependency graph.

## Installation

List available skills:

```bash
npx -y skills add ozrwayne/rw-research-skill --list
```

Install the 4 public entry skills globally (works across Agent Skills-compatible coding agents including **Grok Build**, **Codex**, and **Claude Code**):

```bash
npx -y skills add ozrwayne/rw-research-skill -g --all
```

Or install a single entry skill:

```bash
npx -y skills add ozrwayne/rw-research-skill -g --skill rw-research-router
```

Start a session by calling the router:

```text
Use rw-research-router to assess my current research stage and determine the next single step.
```

## Cross-Model Review with Grok, Codex, and Claude

Real manuscript review (`scripts/cross_model_review.py`) and paired synthetic evaluations (`scripts/cross_model_eval.py`) run across independent providers without model-count majority voting. A finding is classified as **cross-provider** only when at least two distinct providers anchor the issue to the same quoted passage.

Supported providers:

- **`grok`** — Local **Grok Build CLI** (`grok -p ... --model grok-4.6 --json-schema ...`)
- **`xai_api`** — Official **xAI REST API** (`https://api.x.ai/v1/chat/completions` via `XAI_API_KEY`, zero third-party Python dependencies)
- **`codex`** — Local Codex CLI
- **`claude`** — Local Claude CLI

### Quick Start with Grok Build CLI

1. Verify provider preflight with the included Grok multi-provider matrix ([`evals/cross-model/models-grok.json`](evals/cross-model/models-grok.json)):

```bash
python3 scripts/cross_model_review.py preflight \
  --models evals/cross-model/models-grok.json
```

2. Run a multi-provider document review (`.md`, `.txt`, or `.docx`) storing outputs outside the public repository:

```bash
python3 scripts/cross_model_review.py run \
  --document /path/to/manuscript.docx \
  --brief /path/to/review-brief.md \
  --models evals/cross-model/models-grok.json \
  --output-dir /path/to/private-review-records \
  --run-id manuscript-grok-review
```

3. Or run with the official xAI API (`export XAI_API_KEY=...`) using [`evals/cross-model/models-xai-api.json`](evals/cross-model/models-xai-api.json):

```bash
python3 scripts/cross_model_review.py run \
  --document /path/to/manuscript.md \
  --models evals/cross-model/models-xai-api.json \
  --output-dir /path/to/private-review-records \
  --run-id manuscript-xai-api-review
```

## Verification and Tests

Run the full deterministic test suite and repository integrity checks locally (no paid model calls):

```bash
python3 scripts/run_deterministic_tests.py
python3 scripts/check_repository.py
python3 scripts/cross_model_review.py check --models evals/cross-model/models-grok.json
python3 scripts/cross_model_eval.py check --models evals/cross-model/models-xai-api.json
```

## License

Apache-2.0. See [LICENSE](LICENSE).
