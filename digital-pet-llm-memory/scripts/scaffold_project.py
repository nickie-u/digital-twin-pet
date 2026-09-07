#!/usr/bin/env python3
"""Scaffold a GitHub-ready digital pet LLM instruction and memory project."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


TEMPLATES: dict[str, str] = {
    "README.md": r'''# __PROJECT_NAME__

认知驱动型数字宠物的 **LLM 指令理解与记忆** 模块。项目把“坐下”“趴好”“快过来”等自然语言输入映射为预设动作，保存互动记录，并用反馈更新技能掌握度，使后续行为随训练发生变化。

## 核心能力

- **指令理解**：将中文或英文自然语言指令分类为 `sit`、`lie_down`、`come` 或 `unknown`。
- **LLM 接入**：支持 OpenAI 兼容 Chat Completions API；未配置 API Key 时自动使用离线规则兜底。
- **互动记忆**：使用 SQLite 保存指令、识别结果、执行结果、反馈和掌握度变化。
- **学习机制**：表扬或响片提升 mastery，训斥降低 mastery，长时间未训练会缓慢遗忘。
- **行为联动**：每次执行动作前读取 mastery，用其影响成功概率，而不是只保存聊天记录。
- **演示入口**：提供 CLI、FastAPI API 和单页 Web 演示。
- **工程完整**：包含测试、文档、许可证、环境变量示例、`.gitignore` 和 GitHub Actions。

## 项目结构

```text
__PROJECT_NAME__/
├── src/digital_pet_memory/
│   ├── actions.py       # 动作枚举与默认别名
│   ├── models.py        # 数据模型
│   ├── parser.py        # 指令分类与规则兜底
│   ├── llm_client.py    # OpenAI 兼容 LLM 客户端
│   ├── memory.py        # SQLite 互动记忆
│   ├── learning.py      # mastery 学习与遗忘
│   ├── service.py       # 训练流程编排
│   ├── cli.py           # 命令行入口
│   └── api.py           # FastAPI 服务
├── web/index.html       # 单页演示界面
├── tests/               # 单元测试
├── docs/                # 架构、API 与验收文档
├── .github/workflows/   # 自动测试
├── data/                # 本地 SQLite 数据目录（数据库不入库）
├── .env.example         # 环境变量示例
├── pyproject.toml
└── README.md
```

## 快速开始

要求 Python 3.10 或更高版本。

```bash
git clone https://github.com/<你的用户名>/__PROJECT_NAME__.git
cd __PROJECT_NAME__
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

运行一次自动演示：

```bash
python -m digital_pet_memory.cli demo
```

进入交互式训练：

```bash
python -m digital_pet_memory.cli interactive
```

也可以直接使用安装后的命令：

```bash
digital-pet interactive
```

## 启动 API 和 Web 演示

安装 API 依赖：

```bash
pip install -e ".[api]"
```

启动服务：

```bash
uvicorn digital_pet_memory.api:app --reload
```

打开浏览器访问：

```text
http://127.0.0.1:8000
```

常用 API：

- `POST /api/command`：提交指令并执行动作。
- `POST /api/feedback/{interaction_id}`：提交表扬、响片或训斥。
- `GET /api/status`：查看各动作 mastery。
- `GET /api/history`：查看最近互动。
- `GET /api/search?keyword=坐下`：检索互动记录。

## 配置 LLM

复制环境变量示例：

```bash
cp .env.example .env
```

在终端中设置变量，或把变量交给运行环境管理：

```bash
export LLM_API_KEY="你的 API Key"
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_MODEL="gpt-4o-mini"
```

项目使用 OpenAI 兼容接口。只要模型服务支持 `/chat/completions` 并能返回 JSON，就可以通过修改 `LLM_BASE_URL` 和 `LLM_MODEL` 接入。不要把真实 API Key 提交到仓库。

## 学习与记忆逻辑

- mastery 范围：`0.0` 到 `1.0`。
- 成功概率：`0.15 + 0.80 × mastery`，并限制在 5%～95%。
- 正反馈：提高 mastery，动作执行成功时提升幅度更大。
- 负反馈：降低 mastery。
- 遗忘：长时间未训练时，mastery 向基线 `0.05` 缓慢回落。
- SQLite 表：`interactions` 保存互动记录，`mastery` 保存每个动作的最新状态。

详细说明见 `docs/architecture.md`。

## 运行测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖：

- 中文与英文指令分类。
- 未识别输入。
- 正反馈、负反馈与遗忘。
- SQLite 保存、更新、检索和统计。
- “输入指令—执行—反馈—更新状态”的完整流程。

## 验收示例

1. 输入“快坐下”，系统识别为 `sit`。
2. 页面显示宠物执行成功或失败。
3. 点击“响片”或“表扬”，`sit` 的 mastery 上升。
4. 输入“坐下”，成功概率随新的 mastery 改变。
5. 搜索“坐下”，可以看到之前的训练记录。
6. 关闭并重新启动程序，历史记录和 mastery 仍然存在。

更多验收用例见 `docs/evaluation.md`。

## 上传到 GitHub

在项目目录执行：

```bash
git init
git add .
git commit -m "feat: initial digital pet memory MVP"
git branch -M main
git remote add origin https://github.com/<你的用户名>/__PROJECT_NAME__.git
git push -u origin main
```

上传前检查：

```bash
git status
python -m unittest discover -s tests -v
```

确认 `.env` 和 `data/*.db` 没有被 Git 跟踪。

## 第一阶段边界

本项目聚焦“LLM 指令理解与记忆”。以下能力可作为后续阶段，而不是当前 MVP 的必需内容：

- 语音识别与唤醒词。
- Unity 或 3D 宠物动画。
- Motion Matching 和复杂 IK。
- 向量数据库和长期语义记忆。
- 多用户账号系统。

## License

MIT License。详见 `LICENSE`。
''',
    "pyproject.toml": r'''[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "__PROJECT_NAME__"
version = "0.1.0"
description = "LLM instruction understanding and interaction memory for a cognitive digital pet"
readme = "README.md"
requires-python = ">=3.10"
license = {text = "MIT"}
authors = [{name = "__AUTHOR__"}]
dependencies = []

[project.optional-dependencies]
api = [
    "fastapi>=0.110.0",
    "uvicorn[standard]>=0.29.0",
]

[project.scripts]
digital-pet = "digital_pet_memory.cli:main"

[tool.setuptools.packages.find]
where = ["src"]
''',
    "requirements.txt": r'''# Core modules use only the Python standard library.
# Install these optional dependencies when running the API and Web demo.
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
''',
    ".gitignore": r'''# Python
__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
.coverage
htmlcov/

# Virtual environments
.venv/
venv/
env/

# Build outputs
build/
dist/

# Local secrets
.env
.env.*
!.env.example

# Local runtime data
data/*.db
data/*.db-*

# IDE
.vscode/
.idea/
.DS_Store
''',
    ".env.example": r'''# SQLite database path
PET_DB_PATH=data/pet_memory.db

# Optional OpenAI-compatible LLM settings
# Leave LLM_API_KEY empty to use the offline rule-based parser.
LLM_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
''',
    "LICENSE": r'''MIT License

Copyright (c) __YEAR__ __AUTHOR__

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''',
    ".github/workflows/tests.yml": r'''name: tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  unittest:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install package
        run: python -m pip install -e .
      - name: Run unit tests
        run: python -m unittest discover -s tests -v
''',
    "src/digital_pet_memory/__init__.py": r'''"""Digital pet instruction understanding and memory package."""

from .actions import PetAction
from .service import DigitalPetTrainingService

__all__ = ["DigitalPetTrainingService", "PetAction"]
__version__ = "0.1.0"
''',
    "src/digital_pet_memory/actions.py": r'''"""Supported pet actions and default command aliases."""

from __future__ import annotations

from enum import Enum


class PetAction(str, Enum):
    """Actions supported by the first-stage digital pet MVP."""

    SIT = "sit"
    LIE_DOWN = "lie_down"
    COME = "come"
    UNKNOWN = "unknown"

    @classmethod
    def from_value(cls, value: str | None) -> "PetAction":
        """Convert loose model or user output to a supported action."""
        if not value:
            return cls.UNKNOWN
        normalized = value.strip().lower().replace("-", "_").replace(" ", "_")
        aliases = {
            "sit": cls.SIT,
            "sit_down": cls.SIT,
            "坐下": cls.SIT,
            "lie": cls.LIE_DOWN,
            "down": cls.LIE_DOWN,
            "lie_down": cls.LIE_DOWN,
            "趴下": cls.LIE_DOWN,
            "come": cls.COME,
            "come_here": cls.COME,
            "过来": cls.COME,
            "unknown": cls.UNKNOWN,
            "none": cls.UNKNOWN,
        }
        return aliases.get(normalized, cls.UNKNOWN)


ACTION_LABELS: dict[PetAction, str] = {
    PetAction.SIT: "坐下",
    PetAction.LIE_DOWN: "趴下",
    PetAction.COME: "过来",
    PetAction.UNKNOWN: "未识别",
}

COMMAND_ALIASES: dict[PetAction, tuple[str, ...]] = {
    PetAction.SIT: (
        "坐下",
        "坐好",
        "快坐下",
        "给我坐下",
        "sit",
        "sit down",
    ),
    PetAction.LIE_DOWN: (
        "趴下",
        "趴好",
        "卧下",
        "躺下",
        "lie down",
        "lay down",
        "down",
    ),
    PetAction.COME: (
        "过来",
        "快过来",
        "到这里",
        "来我身边",
        "come",
        "come here",
    ),
}
''',
    "src/digital_pet_memory/models.py": r'''"""Dataclasses shared by the parser, memory store, and training service."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from .actions import PetAction


def utc_now_iso() -> str:
    """Return the current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class CommandUnderstanding:
    """Result of mapping natural language to a supported action."""

    raw_text: str
    action: PetAction
    confidence: float
    source: str
    reason: str

    def as_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["action"] = self.action.value
        return data


@dataclass
class MasteryState:
    """Current learning state for one pet action."""

    action: PetAction
    value: float = 0.2
    training_count: int = 0
    success_count: int = 0
    updated_at: str = field(default_factory=utc_now_iso)

    @property
    def success_rate(self) -> float:
        if self.training_count == 0:
            return 0.0
        return self.success_count / self.training_count

    def as_dict(self) -> dict[str, Any]:
        return {
            "action": self.action.value,
            "label": self.action.value,
            "value": round(self.value, 4),
            "training_count": self.training_count,
            "success_count": self.success_count,
            "success_rate": round(self.success_rate, 4),
            "updated_at": self.updated_at,
        }


@dataclass
class InteractionRecord:
    """One command, execution, feedback, and memory update."""

    command_text: str
    action: PetAction
    success: bool
    mastery_before: float
    mastery_after: float
    feedback: str = ""
    note: str = ""
    created_at: str = field(default_factory=utc_now_iso)
    id: int | None = None

    @classmethod
    def from_row(cls, row: Any) -> "InteractionRecord":
        return cls(
            id=row["id"],
            created_at=row["created_at"],
            command_text=row["command_text"],
            action=PetAction.from_value(row["action"]),
            success=bool(row["success"]),
            feedback=row["feedback"] or "",
            mastery_before=float(row["mastery_before"]),
            mastery_after=float(row["mastery_after"]),
            note=row["note"] or "",
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "created_at": self.created_at,
            "command_text": self.command_text,
            "action": self.action.value,
            "success": self.success,
            "feedback": self.feedback,
            "mastery_before": round(self.mastery_before, 4),
            "mastery_after": round(self.mastery_after, 4),
            "note": self.note,
        }
''',
    "src/digital_pet_memory/learning.py": r'''"""Learning, feedback, and forgetting logic for the digital pet."""

from __future__ import annotations

import math
import random
from dataclasses import replace
from datetime import datetime, timezone

from .actions import PetAction
from .models import MasteryState, utc_now_iso

POSITIVE_FEEDBACK_WORDS = (
    "表扬",
    "夸奖",
    "奖励",
    "响片",
    "好棒",
    "真棒",
    "praise",
    "clicker",
    "reward",
    "good",
    "yes",
)

NEGATIVE_FEEDBACK_WORDS = (
    "训斥",
    "批评",
    "不对",
    "错误",
    "不行",
    "bad",
    "scold",
    "wrong",
    "no",
)


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def feedback_polarity(feedback: str) -> bool | None:
    """Return True for reward, False for correction, and None when unknown."""
    normalized = feedback.strip().lower()
    if not normalized:
        return None
    if any(word in normalized for word in POSITIVE_FEEDBACK_WORDS):
        return True
    if any(word in normalized for word in NEGATIVE_FEEDBACK_WORDS):
        return False
    return None


class LearningEngine:
    """Update mastery and use it to influence action success."""

    def __init__(
        self,
        learning_rate: float = 0.12,
        forgetting_rate: float = 0.03,
        baseline: float = 0.05,
    ) -> None:
        self.learning_rate = learning_rate
        self.forgetting_rate = forgetting_rate
        self.baseline = baseline

    def success_probability(self, mastery: float) -> float:
        """Convert mastery into a bounded success probability."""
        return clamp(0.15 + 0.80 * mastery, 0.05, 0.95)

    def decide_success(self, mastery: float, rng: random.Random | None = None) -> bool:
        generator = rng or random.Random()
        return generator.random() < self.success_probability(mastery)

    def apply_forgetting(
        self,
        state: MasteryState,
        now: datetime | None = None,
    ) -> MasteryState:
        """Move mastery slowly toward the baseline after idle time."""
        current_time = now or datetime.now(timezone.utc)
        try:
            updated_at = datetime.fromisoformat(state.updated_at)
            if updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=timezone.utc)
        except ValueError:
            return state

        idle_days = max(0.0, (current_time - updated_at).total_seconds() / 86400)
        if idle_days < 0.01:
            return state
        decayed = self.baseline + (state.value - self.baseline) * math.exp(
            -self.forgetting_rate * idle_days
        )
        return replace(state, value=clamp(decayed), updated_at=current_time.isoformat())

    def update_after_feedback(
        self,
        state: MasteryState,
        *,
        success: bool,
        positive: bool,
    ) -> MasteryState:
        """Apply reward or correction to mastery."""
        if positive:
            strength = 1.0 if success else 0.5
            delta = self.learning_rate * strength * (1.0 - state.value)
        else:
            strength = 1.0 if success else 0.5
            delta = -self.learning_rate * 0.8 * strength * state.value

        return replace(
            state,
            value=clamp(state.value + delta),
            updated_at=utc_now_iso(),
        )
''',
    "src/digital_pet_memory/llm_client.py": r'''"""OpenAI-compatible LLM client for JSON action classification."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from .actions import PetAction


class LLMError(RuntimeError):
    """Raised when the LLM request or response cannot be used."""


class LLMUnavailable(LLMError):
    """Raised when required LLM configuration is missing."""


@dataclass(frozen=True)
class LLMClassification:
    action: PetAction
    confidence: float
    reason: str


class OpenAICompatibleClient:
    """Minimal Chat Completions client implemented with the standard library."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        timeout: float = 20.0,
    ) -> None:
        if not api_key:
            raise LLMUnavailable("LLM_API_KEY is not configured")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    @classmethod
    def from_env(cls) -> "OpenAICompatibleClient":
        return cls(
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        )

    def classify(self, command_text: str) -> LLMClassification:
        system_prompt = (
            "你是数字宠物指令分类器。把用户输入映射为 sit、lie_down、come 或 unknown。"
            "只返回 JSON，不要输出 Markdown。字段必须是 action、confidence、reason。"
            "sit 表示坐下；lie_down 表示趴下或卧下；come 表示过来；其他指令返回 unknown。"
        )
        payload: dict[str, Any] = {
            "model": self.model,
            "temperature": 0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": command_text},
            ],
            "response_format": {"type": "json_object"},
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise LLMError(f"LLM request failed: {exc}") from exc

        try:
            content = json.loads(body)["choices"][0]["message"]["content"]
            data = self._loads_json_object(content)
            action = PetAction.from_value(str(data.get("action", "unknown")))
            confidence = max(0.0, min(1.0, float(data.get("confidence", 0.5))))
            reason = str(data.get("reason", "LLM classification"))
            return LLMClassification(action=action, confidence=confidence, reason=reason)
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise LLMError(f"Invalid LLM classification response: {exc}") from exc

    @staticmethod
    def _loads_json_object(content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.replace("json", "", 1).strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("response does not contain a JSON object")
        parsed = json.loads(cleaned[start : end + 1])
        if not isinstance(parsed, dict):
            raise ValueError("response JSON is not an object")
        return parsed
''',
    "src/digital_pet_memory/parser.py": r'''"""Natural-language command parser with LLM and deterministic fallback."""

from __future__ import annotations

import os
import re

from .actions import COMMAND_ALIASES, PetAction
from .llm_client import LLMError, OpenAICompatibleClient
from .models import CommandUnderstanding

NEGATION_MARKERS = ("不要", "别", "不可以", "不能", "no ", "don't", "do not")


def normalize_command(text: str) -> str:
    """Normalize punctuation and whitespace while preserving word boundaries."""
    normalized = text.strip().lower()
    normalized = re.sub(r"[，。！？!?,.;；：:~～]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


class CommandParser:
    """Map natural-language commands to one of the MVP actions."""

    def __init__(self, llm_client: OpenAICompatibleClient | None = None) -> None:
        self.llm_client = llm_client

    @classmethod
    def from_env(cls) -> "CommandParser":
        if os.getenv("LLM_API_KEY"):
            return cls(OpenAICompatibleClient.from_env())
        return cls()

    def parse(self, command_text: str) -> CommandUnderstanding:
        normalized = normalize_command(command_text)
        if not normalized:
            return CommandUnderstanding(
                raw_text=command_text,
                action=PetAction.UNKNOWN,
                confidence=0.0,
                source="rules",
                reason="empty command",
            )

        llm_error: str | None = None
        if self.llm_client is not None:
            try:
                llm_result = self.llm_client.classify(command_text)
                return CommandUnderstanding(
                    raw_text=command_text,
                    action=llm_result.action,
                    confidence=llm_result.confidence,
                    source="llm",
                    reason=llm_result.reason,
                )
            except LLMError as exc:
                llm_error = str(exc)

        return self._parse_with_rules(command_text, normalized, llm_error)

    def _parse_with_rules(
        self,
        raw_text: str,
        normalized: str,
        llm_error: str | None = None,
    ) -> CommandUnderstanding:
        if any(marker in normalized for marker in NEGATION_MARKERS):
            return CommandUnderstanding(
                raw_text=raw_text,
                action=PetAction.UNKNOWN,
                confidence=0.65,
                source="rules",
                reason="negated commands are outside the MVP action set",
            )

        candidates: list[tuple[int, PetAction, str]] = []
        for action, aliases in COMMAND_ALIASES.items():
            for alias in aliases:
                if self._alias_matches(normalized, alias):
                    candidates.append((len(alias), action, alias))

        if candidates:
            _, action, alias = max(candidates, key=lambda item: item[0])
            exact = normalized == alias
            return CommandUnderstanding(
                raw_text=raw_text,
                action=action,
                confidence=0.98 if exact else 0.86,
                source="rules",
                reason=f"matched alias: {alias}",
            )

        reason = "no supported action matched"
        if llm_error:
            reason += f"; llm fallback activated after: {llm_error}"
        return CommandUnderstanding(
            raw_text=raw_text,
            action=PetAction.UNKNOWN,
            confidence=0.2,
            source="rules",
            reason=reason,
        )

    @staticmethod
    def _alias_matches(normalized: str, alias: str) -> bool:
        alias = normalize_command(alias)
        if not alias:
            return False
        if alias.replace(" ", "").isascii():
            pattern = rf"(?<![a-z]){re.escape(alias)}(?![a-z])"
            return re.search(pattern, normalized) is not None
        return alias in normalized
''',
    "src/digital_pet_memory/memory.py": r'''"""SQLite-backed interaction memory and mastery persistence."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .actions import PetAction
from .models import InteractionRecord, MasteryState, utc_now_iso


class InteractionMemory:
    """Store interactions and action mastery in a local SQLite database."""

    def __init__(self, db_path: str | Path = "data/pet_memory.db") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self.initialize()

    def initialize(self) -> None:
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    command_text TEXT NOT NULL,
                    action TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    feedback TEXT NOT NULL DEFAULT '',
                    mastery_before REAL NOT NULL,
                    mastery_after REAL NOT NULL,
                    note TEXT NOT NULL DEFAULT ''
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS mastery (
                    action TEXT PRIMARY KEY,
                    value REAL NOT NULL,
                    training_count INTEGER NOT NULL,
                    success_count INTEGER NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_interactions_action ON interactions(action)"
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_interactions_created_at ON interactions(created_at)"
            )

    def record_interaction(self, record: InteractionRecord) -> int:
        with self._conn:
            cursor = self._conn.execute(
                """
                INSERT INTO interactions (
                    created_at, command_text, action, success, feedback,
                    mastery_before, mastery_after, note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.created_at,
                    record.command_text,
                    record.action.value,
                    int(record.success),
                    record.feedback,
                    record.mastery_before,
                    record.mastery_after,
                    record.note,
                ),
            )
        return int(cursor.lastrowid)

    def get_interaction(self, interaction_id: int) -> InteractionRecord | None:
        row = self._conn.execute(
            "SELECT * FROM interactions WHERE id = ?", (interaction_id,)
        ).fetchone()
        return InteractionRecord.from_row(row) if row else None

    def update_interaction_feedback(
        self,
        interaction_id: int,
        *,
        feedback: str,
        mastery_after: float,
    ) -> None:
        with self._conn:
            cursor = self._conn.execute(
                """
                UPDATE interactions
                SET feedback = ?, mastery_after = ?
                WHERE id = ?
                """,
                (feedback, mastery_after, interaction_id),
            )
        if cursor.rowcount == 0:
            raise KeyError(f"interaction not found: {interaction_id}")

    def get_mastery(self, action: PetAction) -> MasteryState:
        row = self._conn.execute(
            "SELECT * FROM mastery WHERE action = ?", (action.value,)
        ).fetchone()
        if not row:
            return MasteryState(action=action)
        return MasteryState(
            action=action,
            value=float(row["value"]),
            training_count=int(row["training_count"]),
            success_count=int(row["success_count"]),
            updated_at=row["updated_at"],
        )

    def save_mastery(self, state: MasteryState) -> None:
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO mastery (action, value, training_count, success_count, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(action) DO UPDATE SET
                    value = excluded.value,
                    training_count = excluded.training_count,
                    success_count = excluded.success_count,
                    updated_at = excluded.updated_at
                """,
                (
                    state.action.value,
                    state.value,
                    state.training_count,
                    state.success_count,
                    state.updated_at,
                ),
            )

    def all_mastery(self) -> list[MasteryState]:
        states = []
        for action in (PetAction.SIT, PetAction.LIE_DOWN, PetAction.COME):
            states.append(self.get_mastery(action))
        return states

    def recent_interactions(self, limit: int = 20) -> list[InteractionRecord]:
        rows = self._conn.execute(
            "SELECT * FROM interactions ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [InteractionRecord.from_row(row) for row in rows]

    def search_interactions(self, keyword: str, limit: int = 20) -> list[InteractionRecord]:
        pattern = f"%{keyword.strip()}%"
        rows = self._conn.execute(
            """
            SELECT * FROM interactions
            WHERE command_text LIKE ? OR feedback LIKE ? OR note LIKE ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (pattern, pattern, pattern, limit),
        ).fetchall()
        return [InteractionRecord.from_row(row) for row in rows]

    def stats(self) -> dict[str, dict[str, Any]]:
        rows = self._conn.execute(
            """
            SELECT
                action,
                COUNT(*) AS total,
                SUM(success) AS successes,
                AVG(mastery_after) AS average_mastery
            FROM interactions
            GROUP BY action
            """
        ).fetchall()
        result: dict[str, dict[str, Any]] = {}
        for row in rows:
            total = int(row["total"])
            successes = int(row["successes"] or 0)
            result[row["action"]] = {
                "total": total,
                "successes": successes,
                "success_rate": successes / total if total else 0.0,
                "average_mastery": float(row["average_mastery"] or 0.0),
            }
        return result

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "InteractionMemory":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
''',
    "src/digital_pet_memory/service.py": r'''"""Orchestrate command parsing, action execution, feedback, and memory."""

from __future__ import annotations

import os
import random
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from .actions import ACTION_LABELS, PetAction
from .learning import LearningEngine, feedback_polarity
from .memory import InteractionMemory
from .models import CommandUnderstanding, InteractionRecord, MasteryState, utc_now_iso
from .parser import CommandParser


@dataclass(frozen=True)
class CommandResult:
    """Result returned after the pet attempts a command."""

    interaction_id: int
    understanding: CommandUnderstanding
    success: bool
    mastery_before: float
    mastery_after: float
    message: str

    def as_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["understanding"] = self.understanding.as_dict()
        return data


class DigitalPetTrainingService:
    """Application service for the first-stage digital pet training loop."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        *,
        parser: CommandParser | None = None,
        learning_engine: LearningEngine | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.memory = InteractionMemory(db_path or os.getenv("PET_DB_PATH", "data/pet_memory.db"))
        self.parser = parser or CommandParser.from_env()
        self.learning_engine = learning_engine or LearningEngine()
        self.rng = rng or random.Random()

    def handle_command(
        self,
        command_text: str,
        *,
        forced_success: bool | None = None,
    ) -> CommandResult:
        understanding = self.parser.parse(command_text)

        if understanding.action is PetAction.UNKNOWN:
            record = InteractionRecord(
                command_text=command_text,
                action=PetAction.UNKNOWN,
                success=False,
                mastery_before=0.0,
                mastery_after=0.0,
                note=f"source={understanding.source}; confidence={understanding.confidence:.2f}",
            )
            interaction_id = self.memory.record_interaction(record)
            return CommandResult(
                interaction_id=interaction_id,
                understanding=understanding,
                success=False,
                mastery_before=0.0,
                mastery_after=0.0,
                message="我还不能理解这条指令，请先训练坐下、趴下或过来。",
            )

        state = self.memory.get_mastery(understanding.action)
        state = self.learning_engine.apply_forgetting(state)
        mastery_before = state.value
        success = (
            forced_success
            if forced_success is not None
            else self.learning_engine.decide_success(mastery_before, self.rng)
        )
        state = replace(
            state,
            training_count=state.training_count + 1,
            success_count=state.success_count + int(success),
            updated_at=utc_now_iso(),
        )
        self.memory.save_mastery(state)

        record = InteractionRecord(
            command_text=command_text,
            action=understanding.action,
            success=success,
            mastery_before=mastery_before,
            mastery_after=state.value,
            note=(
                f"source={understanding.source}; "
                f"confidence={understanding.confidence:.2f}; {understanding.reason}"
            ),
        )
        interaction_id = self.memory.record_interaction(record)
        label = ACTION_LABELS[understanding.action]
        message = (
            f"宠物成功执行了“{label}”。请给予表扬或响片。"
            if success
            else f"宠物尝试“{label}”但没有做好。可以训斥后再次训练。"
        )
        return CommandResult(
            interaction_id=interaction_id,
            understanding=understanding,
            success=success,
            mastery_before=mastery_before,
            mastery_after=state.value,
            message=message,
        )

    def submit_feedback(self, interaction_id: int, feedback: str) -> MasteryState:
        record = self.memory.get_interaction(interaction_id)
        if record is None:
            raise KeyError(f"interaction not found: {interaction_id}")
        if record.feedback:
            raise ValueError("该互动已经提交过反馈")
        if record.action is PetAction.UNKNOWN:
            raise ValueError("未识别指令不能更新动作掌握度")

        positive = feedback_polarity(feedback)
        if positive is None:
            raise ValueError("无法识别反馈类型，请使用表扬、响片或训斥")

        state = self.memory.get_mastery(record.action)
        state = self.learning_engine.update_after_feedback(
            state,
            success=record.success,
            positive=positive,
        )
        self.memory.save_mastery(state)
        self.memory.update_interaction_feedback(
            interaction_id,
            feedback=feedback,
            mastery_after=state.value,
        )
        return state

    def status(self) -> list[MasteryState]:
        return self.memory.all_mastery()

    def history(self, limit: int = 20) -> list[InteractionRecord]:
        return self.memory.recent_interactions(limit)

    def search(self, keyword: str, limit: int = 20) -> list[InteractionRecord]:
        return self.memory.search_interactions(keyword, limit)

    def stats(self) -> dict[str, dict[str, Any]]:
        return self.memory.stats()

    def close(self) -> None:
        self.memory.close()

    def __enter__(self) -> "DigitalPetTrainingService":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
''',
    "src/digital_pet_memory/cli.py": r'''"""Command-line interface for the digital pet memory MVP."""

from __future__ import annotations

import argparse
import os
from typing import Sequence

from .models import InteractionRecord, MasteryState
from .service import DigitalPetTrainingService


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="digital-pet",
        description="认知驱动型数字宠物：LLM 指令理解与互动记忆",
    )
    parser.add_argument(
        "--db",
        default=os.getenv("PET_DB_PATH", "data/pet_memory.db"),
        help="SQLite database path (default: %(default)s)",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("interactive", help="进入交互式训练")
    subparsers.add_parser("demo", help="运行一次自动演示")
    subparsers.add_parser("status", help="查看动作掌握度")
    subparsers.add_parser("stats", help="查看训练统计")

    parse_parser = subparsers.add_parser("parse", help="只解析一条指令")
    parse_parser.add_argument("text", help="用户指令")

    train_parser = subparsers.add_parser("train", help="提交指令和可选反馈")
    train_parser.add_argument("text", help="用户指令")
    train_parser.add_argument("--feedback", default="", help="表扬、响片或训斥")
    train_parser.add_argument("--success", action="store_true", help="强制执行成功")
    train_parser.add_argument("--fail", action="store_true", help="强制执行失败")

    history_parser = subparsers.add_parser("history", help="查看最近互动")
    history_parser.add_argument("--limit", type=int, default=10)

    search_parser = subparsers.add_parser("search", help="按关键词检索互动")
    search_parser.add_argument("keyword")
    search_parser.add_argument("--limit", type=int, default=10)
    return parser


def print_state(state: MasteryState) -> None:
    print(
        f"{state.action.value:>8} | mastery={state.value:.3f} | "
        f"training={state.training_count} | success={state.success_count}"
    )


def print_record(record: InteractionRecord) -> None:
    print(
        f"#{record.id} [{record.created_at}] {record.command_text} -> "
        f"{record.action.value} | success={record.success} | "
        f"mastery={record.mastery_before:.3f}->{record.mastery_after:.3f} | "
        f"feedback={record.feedback or '-'}"
    )


def interactive(service: DigitalPetTrainingService) -> None:
    print("输入训练指令，例如：快坐下、趴好、过来。输入 q 退出。")
    while True:
        command = input("\n指令> ").strip()
        if command.lower() in {"q", "quit", "exit"}:
            break
        result = service.handle_command(command)
        print(result.message)
        print(
            f"识别：{result.understanding.action.value} "
            f"({result.understanding.source}, confidence={result.understanding.confidence:.2f})"
        )
        if result.understanding.action.value == "unknown":
            continue
        feedback = input("反馈（表扬/响片/训斥，直接回车跳过）> ").strip()
        if not feedback:
            continue
        try:
            state = service.submit_feedback(result.interaction_id, feedback)
            print_state(state)
        except (KeyError, ValueError) as exc:
            print(f"反馈失败：{exc}")


def demo(service: DigitalPetTrainingService) -> None:
    examples = [
        ("快坐下", True, "响片"),
        ("趴好", True, "表扬"),
        ("快过来", False, "训斥"),
        ("转个圈", False, ""),
    ]
    for text, success, feedback in examples:
        result = service.handle_command(text, forced_success=success)
        print(f"\n指令：{text}")
        print(result.message)
        print(f"识别：{result.understanding.action.value}，置信度：{result.understanding.confidence:.2f}")
        if feedback:
            state = service.submit_feedback(result.interaction_id, feedback)
            print(f"反馈：{feedback}")
            print_state(state)
    print("\n当前状态：")
    for state in service.status():
        print_state(state)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_argument_parser().parse_args(argv)
    command = args.command or "interactive"

    with DigitalPetTrainingService(args.db) as service:
        if command == "interactive":
            interactive(service)
        elif command == "demo":
            demo(service)
        elif command == "status":
            for state in service.status():
                print_state(state)
        elif command == "stats":
            for action, item in service.stats().items():
                print(
                    f"{action}: total={item['total']}, successes={item['successes']}, "
                    f"success_rate={item['success_rate']:.2%}, "
                    f"avg_mastery={item['average_mastery']:.3f}"
                )
        elif command == "parse":
            result = service.parser.parse(args.text)
            print(result.as_dict())
        elif command == "train":
            if args.success and args.fail:
                raise SystemExit("--success 和 --fail 不能同时使用")
            forced = True if args.success else False if args.fail else None
            result = service.handle_command(args.text, forced_success=forced)
            print(result.as_dict())
            if args.feedback:
                state = service.submit_feedback(result.interaction_id, args.feedback)
                print(state.as_dict())
        elif command == "history":
            for record in service.history(args.limit):
                print_record(record)
        elif command == "search":
            for record in service.search(args.keyword, args.limit):
                print_record(record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
''',
    "src/digital_pet_memory/api.py": r'''"""FastAPI application for the digital pet training loop."""

from __future__ import annotations

import os
from pathlib import Path

from .service import DigitalPetTrainingService

try:
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.staticfiles import StaticFiles
    from pydantic import BaseModel, Field
except ImportError as exc:  # pragma: no cover - exercised only without optional deps
    raise ImportError(
        "API dependencies are missing. Install them with: pip install -e '.[api]'"
    ) from exc


class CommandRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class FeedbackRequest(BaseModel):
    feedback: str = Field(min_length=1, max_length=100)


service = DigitalPetTrainingService(os.getenv("PET_DB_PATH", "data/pet_memory.db"))
app = FastAPI(
    title="Digital Pet LLM Memory",
    version="0.1.0",
    description="Instruction understanding and interaction memory for a cognitive digital pet.",
)


@app.post("/api/command")
def create_command(request: CommandRequest) -> dict:
    try:
        return service.handle_command(request.text).as_dict()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/feedback/{interaction_id}")
def create_feedback(interaction_id: int, request: FeedbackRequest) -> dict:
    try:
        return service.submit_feedback(interaction_id, request.feedback).as_dict()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="interaction not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/status")
def get_status() -> list[dict]:
    return [state.as_dict() for state in service.status()]


@app.get("/api/history")
def get_history(limit: int = Query(default=20, ge=1, le=100)) -> list[dict]:
    return [record.as_dict() for record in service.history(limit)]


@app.get("/api/search")
def search_history(
    keyword: str = Query(min_length=1, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict]:
    return [record.as_dict() for record in service.search(keyword, limit)]


@app.get("/api/stats")
def get_stats() -> dict:
    return service.stats()


WEB_DIR = Path(__file__).resolve().parents[2] / "web"
if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
''',
    "web/index.html": r'''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>数字宠物训练台</title>
  <style>
    :root { color-scheme: light; --primary: #4f46e5; --bg: #f6f7fb; --card: #fff; --text: #172033; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); }
    main { max-width: 1080px; margin: 0 auto; padding: 32px 20px 56px; }
    h1 { margin: 0 0 8px; font-size: 32px; }
    .subtitle { margin: 0 0 24px; color: #667085; }
    .grid { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(280px, .8fr); gap: 20px; }
    .card { background: var(--card); border: 1px solid #e6e8f0; border-radius: 18px; padding: 20px; box-shadow: 0 8px 24px rgba(15, 23, 42, .06); }
    .input-row { display: flex; gap: 10px; }
    input { width: 100%; border: 1px solid #d0d5dd; border-radius: 12px; padding: 12px 14px; font-size: 16px; }
    button { border: 0; border-radius: 12px; padding: 12px 16px; background: var(--primary); color: #fff; font-weight: 700; cursor: pointer; }
    button.secondary { background: #eef2ff; color: #3730a3; }
    button.danger { background: #fee4e2; color: #b42318; }
    button:disabled { opacity: .45; cursor: not-allowed; }
    .pet { margin: 22px auto; width: 180px; height: 180px; border-radius: 45% 55% 50% 50%; background: linear-gradient(135deg, #c7d2fe, #818cf8); position: relative; transition: transform .25s; }
    .pet::before, .pet::after { content: ""; position: absolute; top: 64px; width: 16px; height: 16px; border-radius: 50%; background: #111827; }
    .pet::before { left: 48px; } .pet::after { right: 48px; }
    .pet.success { transform: translateY(-12px) rotate(-3deg); }
    .pet.fail { transform: rotate(5deg) scale(.96); filter: saturate(.75); }
    .result { min-height: 92px; padding: 14px; border-radius: 14px; background: #f8fafc; line-height: 1.65; }
    .actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
    .state { display: grid; gap: 10px; }
    .state-item { padding: 12px; border-radius: 12px; background: #f8fafc; }
    meter { width: 100%; height: 14px; }
    ul { padding-left: 20px; }
    li { margin: 8px 0; }
    .history { max-height: 340px; overflow: auto; }
    @media (max-width: 780px) { .grid { grid-template-columns: 1fr; } .input-row { flex-direction: column; } }
  </style>
</head>
<body>
<main>
  <h1>数字宠物训练台</h1>
  <p class="subtitle">输入指令 → 宠物执行 → 提交反馈 → 更新记忆与掌握度</p>
  <section class="grid">
    <div class="card">
      <div class="input-row">
        <input id="command" placeholder="例如：快坐下 / 趴好 / 过来" autofocus>
        <button id="send">发送指令</button>
      </div>
      <div id="pet" class="pet" aria-label="数字宠物"></div>
      <div id="result" class="result">等待第一条训练指令。</div>
      <div class="actions">
        <button class="secondary" data-feedback="表扬" disabled>表扬</button>
        <button class="secondary" data-feedback="响片" disabled>响片</button>
        <button class="danger" data-feedback="训斥" disabled>训斥</button>
      </div>
    </div>
    <div class="card">
      <h2>掌握度</h2>
      <div id="status" class="state"></div>
    </div>
  </section>
  <section class="card" style="margin-top:20px">
    <h2>互动记忆</h2>
    <div class="input-row" style="margin-bottom:12px">
      <input id="keyword" placeholder="搜索关键词，例如：坐下">
      <button id="search" class="secondary">搜索</button>
      <button id="refresh" class="secondary">刷新</button>
    </div>
    <ul id="history" class="history"></ul>
  </section>
</main>
<script>
let currentInteractionId = null;
const result = document.querySelector('#result');
const pet = document.querySelector('#pet');
const feedbackButtons = [...document.querySelectorAll('[data-feedback]')];

function setFeedbackEnabled(enabled) {
  feedbackButtons.forEach(button => button.disabled = !enabled);
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || '请求失败');
  return data;
}

async function sendCommand() {
  const input = document.querySelector('#command');
  const text = input.value.trim();
  if (!text) return;
  const data = await requestJson('/api/command', {
    method: 'POST',
    body: JSON.stringify({ text }),
  });
  currentInteractionId = data.interaction_id;
  const action = data.understanding.action;
  pet.className = 'pet ' + (data.success ? 'success' : 'fail');
  result.innerHTML = `
    <strong>${data.message}</strong><br>
    识别动作：<code>${action}</code>；来源：${data.understanding.source}；置信度：${data.understanding.confidence}<br>
    训练前 mastery：${data.mastery_before.toFixed(3)}
  `;
  setFeedbackEnabled(action !== 'unknown');
  input.value = '';
  await loadStatus();
  await loadHistory();
}

async function submitFeedback(feedback) {
  if (!currentInteractionId) return;
  const state = await requestJson(`/api/feedback/${currentInteractionId}`, {
    method: 'POST',
    body: JSON.stringify({ feedback }),
  });
  result.innerHTML += `<br><strong>已提交反馈：${feedback}</strong>，最新 mastery：${state.value.toFixed(3)}`;
  setFeedbackEnabled(false);
  await loadStatus();
  await loadHistory();
}

async function loadStatus() {
  const states = await requestJson('/api/status');
  document.querySelector('#status').innerHTML = states.map(item => `
    <div class="state-item">
      <strong>${item.action}</strong>
      <meter min="0" max="1" value="${item.value}"></meter>
      <span>mastery ${(item.value * 100).toFixed(1)}%｜训练 ${item.training_count} 次｜成功率 ${(item.success_rate * 100).toFixed(1)}%</span>
    </div>
  `).join('');
}

function renderHistory(records) {
  document.querySelector('#history').innerHTML = records.map(item => `
    <li>#${item.id}｜${item.command_text} → ${item.action}｜${item.success ? '成功' : '失败'}｜
    ${item.mastery_before.toFixed(3)} → ${item.mastery_after.toFixed(3)}｜${item.feedback || '未反馈'}</li>
  `).join('');
}

async function loadHistory(keyword = '') {
  const url = keyword ? `/api/search?keyword=${encodeURIComponent(keyword)}` : '/api/history';
  renderHistory(await requestJson(url));
}

document.querySelector('#send').addEventListener('click', sendCommand);
document.querySelector('#command').addEventListener('keydown', event => {
  if (event.key === 'Enter') sendCommand();
});
feedbackButtons.forEach(button => button.addEventListener('click', () => submitFeedback(button.dataset.feedback)));
document.querySelector('#search').addEventListener('click', () => loadHistory(document.querySelector('#keyword').value.trim()));
document.querySelector('#refresh').addEventListener('click', () => loadHistory());

loadStatus();
loadHistory();
</script>
</body>
</html>
''',
    "docs/architecture.md": r'''# 架构说明

## 数据流

```text
用户指令
  ↓
CommandParser
  ├─ OpenAI 兼容 LLM（配置 API Key 时）
  └─ 离线规则兜底
  ↓
CommandUnderstanding { action, confidence, source, reason }
  ↓
DigitalPetTrainingService
  ├─ 读取 mastery
  ├─ 应用遗忘
  ├─ 根据成功概率执行动作
  └─ 写入 InteractionRecord
  ↓
用户反馈（表扬 / 响片 / 训斥）
  ↓
LearningEngine 更新 mastery
  ↓
SQLite 持久化
```

## 模块职责

| 模块 | 职责 |
|---|---|
| `actions.py` | 定义 `sit`、`lie_down`、`come`、`unknown` 和默认别名 |
| `parser.py` | 对自然语言指令做标准化和分类 |
| `llm_client.py` | 调用 OpenAI 兼容接口并要求返回 JSON |
| `learning.py` | 计算成功概率、正反馈、负反馈和遗忘 |
| `memory.py` | 保存互动记录与 mastery 状态 |
| `service.py` | 串联解析、执行、反馈和记忆更新 |
| `cli.py` | 提供本地演示和调试命令 |
| `api.py` | 提供 Web 页面使用的 HTTP API |

## 学习公式

### 成功概率

```text
p(success) = clamp(0.15 + 0.80 × mastery, 0.05, 0.95)
```

### 正反馈

```text
mastery_new = mastery + learning_rate × strength × (1 - mastery)
```

- 默认 `learning_rate = 0.12`。
- 动作执行成功时 `strength = 1.0`。
- 动作执行失败但用户仍给予鼓励时 `strength = 0.5`。

### 负反馈

```text
mastery_new = mastery - learning_rate × 0.8 × strength × mastery
```

### 遗忘

```text
mastery_new = baseline + (mastery - baseline) × e^(-forgetting_rate × idle_days)
```

默认 `baseline = 0.05`，`forgetting_rate = 0.03`。遗忘不会让训练次数或成功次数消失，只会影响当前 mastery。

## SQLite 数据表

### `interactions`

| 字段 | 含义 |
|---|---|
| `id` | 互动编号 |
| `created_at` | UTC 时间 |
| `command_text` | 用户原始输入 |
| `action` | 识别动作 |
| `success` | 是否执行成功 |
| `feedback` | 用户反馈 |
| `mastery_before` | 训练前掌握度 |
| `mastery_after` | 反馈后掌握度 |
| `note` | 解析来源、置信度和原因 |

### `mastery`

| 字段 | 含义 |
|---|---|
| `action` | 动作标识 |
| `value` | 当前 mastery |
| `training_count` | 训练次数 |
| `success_count` | 成功次数 |
| `updated_at` | 最近更新时间 |

## LLM 输入输出约定

系统提示要求模型只返回 JSON：

```json
{
  "action": "sit",
  "confidence": 0.94,
  "reason": "用户表达了坐下指令"
}
```

允许的 `action` 只有：`sit`、`lie_down`、`come`、`unknown`。返回其他值时按 `unknown` 处理。请求失败或响应格式不合法时，服务自动使用离线规则兜底。

## 设计边界

LLM 不直接生成宠物动画，也不根据任意新指令生成新动作。第一阶段只将自然语言映射到预设动作，以验证“指令—行为—反馈—学习”闭环。
''',
    "docs/api.md": r'''# API 说明

默认地址：`http://127.0.0.1:8000`

启动：

```bash
pip install -e ".[api]"
uvicorn digital_pet_memory.api:app --reload
```

## 提交指令

`POST /api/command`

请求：

```json
{
  "text": "快坐下"
}
```

响应：

```json
{
  "interaction_id": 1,
  "understanding": {
    "raw_text": "快坐下",
    "action": "sit",
    "confidence": 0.86,
    "source": "rules",
    "reason": "matched alias: 快坐下"
  },
  "success": true,
  "mastery_before": 0.2,
  "mastery_after": 0.2,
  "message": "宠物成功执行了“坐下”。请给予表扬或响片。"
}
```

## 提交反馈

`POST /api/feedback/{interaction_id}`

请求：

```json
{
  "feedback": "响片"
}
```

响应：

```json
{
  "action": "sit",
  "value": 0.296,
  "training_count": 1,
  "success_count": 1,
  "success_rate": 1.0,
  "updated_at": "2026-08-11T12:00:00+00:00"
}
```

可用反馈：

- 正反馈：表扬、夸奖、奖励、响片、praise、clicker、good。
- 负反馈：训斥、批评、不对、错误、bad、scold、wrong。

## 查看状态

`GET /api/status`

返回三个动作的 mastery、训练次数、成功次数和成功率。

## 查看历史

`GET /api/history?limit=20`

按互动编号倒序返回最近记录。

## 搜索历史

`GET /api/search?keyword=坐下&limit=20`

在原始指令、反馈和备注中做关键词匹配。

## 查看统计

`GET /api/stats`

按动作返回训练次数、成功次数、成功率和平均 mastery。

## 错误

- `400`：参数不合法、反馈无法识别或互动已提交反馈。
- `404`：互动编号不存在。
''',
    "docs/evaluation.md": r'''# 验收与评估

## 指令分类测试集

| 编号 | 输入 | 期望动作 |
|---:|---|---|
| 1 | 坐下 | `sit` |
| 2 | 快坐下 | `sit` |
| 3 | 坐好 | `sit` |
| 4 | 趴下 | `lie_down` |
| 5 | 趴好 | `lie_down` |
| 6 | 卧下 | `lie_down` |
| 7 | 过来 | `come` |
| 8 | 快过来 | `come` |
| 9 | 到这里 | `come` |
| 10 | 转个圈 | `unknown` |

预期：前 9 条被正确映射，最后一条返回 `unknown`。

## 学习效果验收

1. 清空本地数据库。
2. 输入“坐下”并强制执行成功。
3. 提交“响片”，确认 `sit` mastery 上升。
4. 输入“趴下”并强制执行失败。
5. 提交“训斥”，确认 `lie_down` mastery 下降。
6. 重新启动程序，确认 mastery 与互动记录仍然存在。

## 记忆检索验收

1. 连续训练“坐下”三次。
2. 在 Web 页面搜索“坐下”。
3. 确认至少返回三条记录。
4. 检查每条记录包含动作、成功状态、反馈和 mastery 变化。

## 演示流程

```text
输入“快坐下”
  → 返回 sit
  → 根据当前 mastery 显示成功或失败
  → 点击“表扬”或“响片”
  → mastery 上升
  → 再次输入“坐下”
  → 新 mastery 参与成功概率计算
```

## 课堂展示建议

- 先演示离线规则模式，保证现场网络异常时仍可运行。
- 再展示 `.env.example`，说明配置 API Key 后可以使用 LLM。
- 最后展示 SQLite 持久化：关闭程序、重新启动、查看历史记录。

## 当前版本的合理限制

- 否定句（如“不要坐下”）会返回 `unknown`，不推断反向动作。
- 同义词库较小，主要覆盖第一阶段演示场景。
- 响片归因采用“用户针对最近一次互动提交反馈”的简化方式。
- 长期语义记忆和向量检索属于后续阶段。
''',
    "tests/test_parser.py": r'''from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from digital_pet_memory.actions import PetAction
from digital_pet_memory.parser import CommandParser


class CommandParserTest(unittest.TestCase):
    def setUp(self):
        self.parser = CommandParser()

    def test_chinese_action_variants(self):
        cases = {
            "快坐下": PetAction.SIT,
            "趴好": PetAction.LIE_DOWN,
            "快过来": PetAction.COME,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                result = self.parser.parse(text)
                self.assertEqual(result.action, expected)
                self.assertEqual(result.source, "rules")
                self.assertGreater(result.confidence, 0.8)

    def test_english_action(self):
        self.assertEqual(self.parser.parse("please sit down").action, PetAction.SIT)

    def test_unknown_action(self):
        result = self.parser.parse("转个圈")
        self.assertEqual(result.action, PetAction.UNKNOWN)

    def test_negated_command_is_unknown(self):
        result = self.parser.parse("不要坐下")
        self.assertEqual(result.action, PetAction.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
''',
    "tests/test_learning.py": r'''from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from digital_pet_memory.actions import PetAction
from digital_pet_memory.learning import LearningEngine, feedback_polarity
from digital_pet_memory.models import MasteryState


class LearningEngineTest(unittest.TestCase):
    def setUp(self):
        self.engine = LearningEngine()
        self.state = MasteryState(action=PetAction.SIT, value=0.4)

    def test_positive_feedback_increases_mastery(self):
        updated = self.engine.update_after_feedback(
            self.state,
            success=True,
            positive=True,
        )
        self.assertGreater(updated.value, self.state.value)

    def test_negative_feedback_decreases_mastery(self):
        updated = self.engine.update_after_feedback(
            self.state,
            success=True,
            positive=False,
        )
        self.assertLess(updated.value, self.state.value)

    def test_forgetting_moves_toward_baseline(self):
        old_time = datetime.now(timezone.utc) - timedelta(days=30)
        self.state.updated_at = old_time.isoformat()
        updated = self.engine.apply_forgetting(self.state, now=datetime.now(timezone.utc))
        self.assertLess(updated.value, self.state.value)
        self.assertGreaterEqual(updated.value, self.engine.baseline)

    def test_feedback_words(self):
        self.assertTrue(feedback_polarity("响片"))
        self.assertFalse(feedback_polarity("训斥"))
        self.assertIsNone(feedback_polarity("随便点一下"))

    def test_success_probability_is_bounded(self):
        self.assertEqual(self.engine.success_probability(-1), 0.05)
        self.assertEqual(self.engine.success_probability(2), 0.95)


if __name__ == "__main__":
    unittest.main()
''',
    "tests/test_memory.py": r'''from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from digital_pet_memory.actions import PetAction
from digital_pet_memory.memory import InteractionMemory
from digital_pet_memory.models import InteractionRecord, MasteryState


class InteractionMemoryTest(unittest.TestCase):
    def test_record_search_and_stats(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "memory.db"
            with InteractionMemory(db_path) as memory:
                record_id = memory.record_interaction(
                    InteractionRecord(
                        command_text="快坐下",
                        action=PetAction.SIT,
                        success=True,
                        feedback="响片",
                        mastery_before=0.2,
                        mastery_after=0.296,
                    )
                )
                self.assertGreater(record_id, 0)

                loaded = memory.get_interaction(record_id)
                self.assertEqual(loaded.command_text, "快坐下")
                self.assertEqual(len(memory.search_interactions("坐下")), 1)

                memory.save_mastery(
                    MasteryState(
                        action=PetAction.SIT,
                        value=0.296,
                        training_count=1,
                        success_count=1,
                    )
                )
                self.assertAlmostEqual(memory.get_mastery(PetAction.SIT).value, 0.296)
                self.assertEqual(memory.stats()["sit"]["total"], 1)

            self.assertTrue(db_path.exists())


if __name__ == "__main__":
    unittest.main()
''',
    "tests/test_service.py": r'''from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from digital_pet_memory.actions import PetAction
from digital_pet_memory.service import DigitalPetTrainingService


class DigitalPetTrainingServiceTest(unittest.TestCase):
    def test_full_training_loop(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "memory.db"
            with DigitalPetTrainingService(db_path) as service:
                result = service.handle_command("快坐下", forced_success=True)
                self.assertEqual(result.understanding.action, PetAction.SIT)
                self.assertTrue(result.success)

                state = service.submit_feedback(result.interaction_id, "响片")
                self.assertGreater(state.value, result.mastery_before)

                history = service.history()
                self.assertEqual(len(history), 1)
                self.assertEqual(history[0].feedback, "响片")
                self.assertGreater(history[0].mastery_after, history[0].mastery_before)

    def test_unknown_command_is_recorded_without_mastery(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "memory.db"
            with DigitalPetTrainingService(db_path) as service:
                result = service.handle_command("转个圈", forced_success=True)
                self.assertEqual(result.understanding.action, PetAction.UNKNOWN)
                self.assertFalse(result.success)
                self.assertEqual(len(service.search("转个圈")), 1)

    def test_duplicate_feedback_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path = Path(directory) / "memory.db"
            with DigitalPetTrainingService(db_path) as service:
                result = service.handle_command("过来", forced_success=True)
                service.submit_feedback(result.interaction_id, "表扬")
                with self.assertRaises(ValueError):
                    service.submit_feedback(result.interaction_id, "表扬")


if __name__ == "__main__":
    unittest.main()
''',
    "data/.gitkeep": "",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a GitHub-ready digital pet LLM instruction and memory repository."
    )
    parser.add_argument("--output", required=True, help="Target project directory")
    parser.add_argument(
        "--project-name",
        default="digital-pet-llm-memory",
        help="Repository/package distribution name",
    )
    parser.add_argument(
        "--author",
        default="Digital Pet Project Team",
        help="Author name used in pyproject.toml and LICENSE",
    )
    parser.add_argument(
        "--year",
        default="2026",
        help="Copyright year",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite files previously generated in a non-empty directory",
    )
    return parser.parse_args()


def validate_project_name(name: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,80}", name):
        raise ValueError(
            "project name must use 3-81 lowercase letters, numbers, dots, hyphens, or underscores"
        )


def render_templates(project_name: str, author: str, year: str) -> dict[str, str]:
    replacements = {
        "__PROJECT_NAME__": project_name,
        "__AUTHOR__": author,
        "__YEAR__": year,
    }
    rendered: dict[str, str] = {}
    for relative_path, content in TEMPLATES.items():
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)
        rendered[relative_path] = content
    return rendered


def write_project(output_dir: Path, files: dict[str, str], *, force: bool) -> list[Path]:
    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise FileExistsError(
            f"target directory is not empty: {output_dir}. Use --force to overwrite generated files."
        )
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for relative_path, content in files.items():
        path = output_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def main() -> int:
    args = parse_args()
    validate_project_name(args.project_name)
    output_dir = Path(args.output).expanduser().resolve()
    files = render_templates(args.project_name, args.author, args.year)
    written = write_project(output_dir, files, force=args.force)

    print(f"Generated {len(written)} files in {output_dir}")
    print("\nNext steps:")
    print(f"  cd {output_dir}")
    print("  python3 -m unittest discover -s tests -v")
    print("  python3 -m venv .venv && source .venv/bin/activate")
    print("  pip install -e .")
    print("  python -m digital_pet_memory.cli demo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
