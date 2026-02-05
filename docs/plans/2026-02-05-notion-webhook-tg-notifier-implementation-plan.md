# Notion Webhook Telegram 通知服务 Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个完整的 Notion Webhook → FastAPI 接入 → Telegram 通知服务，并直接利用 im-project-management 里的数据库/用户配置实现一键通知。

**Architecture:** FastAPI 提供 `/webhook/notion` 和 Telegram `/start` 接口；配置/数据库映射通过新建的配置文件加载，初始数据从 `im-project-management/config` 中读取并初始化，事件去重与绑定记录保存在 SQLite，通知通过 Telegram Bot HTTP API 发送；所有模块均通过 pytest 单元测试覆盖。

**Tech Stack:** Python 3.11+, FastAPI, httpx, python-dotenv, PyYAML, python-telegram-bot（或直接 HTTP 请求）、pytest, SQLite, Docker。

---

### Task 1: 配置/数据层搭建（im-project-management 数据导入）

**Files:**
- Create: `src/config_loader.py`
- Create: `src/importers/im_pm.py`
- Create: `tests/test_config_loader.py`

**Step 1: 写失败测试**
```python
def test_config_loader_reads_notions(tmp_path):
    loader = ConfigLoader(config_dir="im-project-management/config")
    dbs = loader.notions()
    users = loader.members()
    assert any(db["id"] == "821305f1-139f-4220-b92f-b2c463e43c86" for db in dbs)
    assert any(user["tg_id"] == 7510111701 for user in users)
```

**Step 2: 运行测试**
Run: `pytest tests/test_config_loader.py -k config_loader -v`
Expected: FAIL because ConfigLoader not implemented.

**Step 3: 最小实现**
```python
class ConfigLoader:
    def __init__(self, config_dir="config"):
        self.dir = Path(config_dir)
    def _read_yaml(self, name):
        with open(self.dir / name) as f:
            return yaml.safe_load(f)
    def notions(self):
        return self._read_yaml("database-schema.yaml")["databases"]
    def members(self):
        return self._read_yaml("team-mapping.yaml")["members"]
```

**Step 4: 运行测试**
Run: `pytest tests/test_config_loader.py -k config_loader -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/config_loader.py src/importers/im_pm.py tests/test_config_loader.py docs/plans/2026-02-05-notion-webhook-tg-notifier-implementation-plan.md` then `git commit -m "chore: add config importer"` (或由于仓库未初始化，记录后续再执行)。

### Task 2: 数据库层（SQLite 表 + DAO）

**Files:**
- Create: `src/database.py`
- Modify: `src/config_loader.py` to expose schema paths
- Create: `tests/test_database.py`

**Step 1: 写失败测试**
```python
from database import Database

def test_database_creates_tables(tmp_path):
    db_path = tmp_path / "app.db"
    db = Database(str(db_path))
    db.ensure_tables()
    tables = db.fetch("SELECT name FROM sqlite_master WHERE type='table'")
    assert {row[0] for row in tables} >= {"users", "sent_events"}
```

**Step 2: 运行测试**
Run: `pytest tests/test_database.py -k ensure_tables -v`
Expected: FAIL (database module not implemented).

**Step 3: 最小实现**
```python
class Database:
    def __init__(self, path):
        self.conn = sqlite3.connect(path, check_same_thread=False)
    def ensure_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS users (...)
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS sent_events (...)
        """)
        self.conn.commit()
    def fetch(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()
```

**Step 4: 运行测试**
Run: `pytest tests/test_database.py -k ensure_tables -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/database.py tests/test_database.py` and `git commit -m "feat: add sqlite schema"` (or pending git init).

### Task 3: Notion 客户端与事件解析

**Files:**
- Create: `src/notion_client.py`
- Create: `tests/test_notion_client.py`

**Step 1: 写失败测试**
```python
from notion_client import NotionClient

def test_signature_validation_fails():
    client = NotionClient(secret="secret")
    assert not client.verify_signature(b"payload", "bad")
```

**Step 2: 运行测试**
Run: `pytest tests/test_notion_client.py -k signature -v`
Expected: FAIL

**Step 3: 最小实现**
```python
class NotionClient:
    def __init__(self, secret):
        self.secret = secret.encode()
    def verify_signature(self, body, signature):
        expected = hmac.new(self.secret, body, hashes.SHA256()).hexdigest()
        return hmac.compare_digest(expected, signature)
```

**Step 4: 运行测试**
Run: `pytest tests/test_notion_client.py -k signature -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/notion_client.py tests/test_notion_client.py` and commit message.

### Task 4: Telegram 通知模块

**Files:**
- Create: `src/notifier.py`
- Create: `tests/test_notifier.py`

**Step 1: 写失败测试**
```python
from notifier import Notifier

def test_build_message():
    msg = Notifier.build_message(database="BugList", title="Bug", status="开发中", actor="storm")
    assert "BugList" in msg and "storm" in msg
```

**Step 2: 运行测试**
Run: `pytest tests/test_notifier.py -k build_message -v`
Expected: FAIL

**Step 3: 最小实现**
```python
class Notifier:
    def __init__(self, token):
        self.token = token
    @staticmethod
    def build_message(**kwargs):
        lines = [f"数据库：{kwargs['database']}"]
        lines.append(f"标题：{kwargs['title']}")
        return "\n".join(lines)
```

**Step 4: 运行测试**
Run: `pytest tests/test_notifier.py -k build_message -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/notifier.py tests/test_notifier.py` and commit.

### Task 5: Telegram Bot 绑定流程

**Files:**
- Create: `src/bot.py`
- Create: `tests/test_bot.py`

**Step 1: 写失败测试**
```python
from bot import BotHandler

def test_start_flow_records_user(tmp_path):
    db = Database(str(tmp_path / "app.db"))
    bot = BotHandler(db)
    response = bot.handle_start(123, "door@example.com")
    assert "绑定成功" in response
```

**Step 2: 运行测试**
Run: `pytest tests/test_bot.py -k start_flow -v`
Expected: FAIL

**Step 3: 最小实现**
```python
class BotHandler:
    def __init__(self, db):
        self.db = db
    def handle_start(self, tg_id, notion_email):
        self.db.upsert_user(tg_id, notion_email)
        return "绑定成功"
```

**Step 4: 运行测试**
Run: `pytest tests/test_bot.py -k start_flow -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/bot.py tests/test_bot.py` and commit.

### Task 6: Webhook 路由与通知流程

**Files:**
- Create: `src/webhook.py`
- Create: `tests/test_webhook.py`

**Step 1: 写失败测试**
```python
from webhook import router, NotionWebhookHandler

def test_webhook_dedup(tmp_path):
    handler = NotionWebhookHandler(Database(str(tmp_path / "app.db")), NotionClient("secret"), Notifier("token"))
    response = handler.handle(event_id="evt", payload={}, signature="bad")
    assert response.status_code == 401
```

**Step 2: 运行测试**
Run: `pytest tests/test_webhook.py -k dedup -v`
Expected: FAIL

**Step 3: 最小实现**
```python
@router.post("/webhook/notion")
async def notion_webhook(...):
    if not client.verify_signature(...):
        raise HTTPException(status_code=401)
    if handler.is_duplicate(event_id):
        return JSONResponse({"status":"ignored"})
```

**Step 4: 运行测试**
Run: `pytest tests/test_webhook.py -k dedup -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/webhook.py tests/test_webhook.py` and commit.

### Task 7: 应用入口与执行环境

**Files:**
- Create: `src/main.py`
- Modify: `.env.example`, `requirements.txt`

**Step 1: 写失败测试**
```python
from main import create_app

def test_app_includes_routes():
    app = create_app()
    assert "/webhook/notion" in {route.path for route in app.routes}
```

**Step 2: 运行测试**
Run: `pytest tests/test_main.py -k includes_routes -v`
Expected: FAIL

**Step 3: 最小实现**
```python
def create_app():
    app = FastAPI()
    app.include_router(router)
    return app
```

**Step 4: 运行测试**
Run: `pytest tests/test_main.py -k includes_routes -v`
Expected: PASS

**Step 5: 提交**
Run: `git add src/main.py requirements.txt .env.example` and commit.

### Task 8: 容器化与部署说明

**Files:**
- Modify: `Dockerfile`, `docker-compose.yml`
- Create: `docs/deployment.md`

**Step 1: 写失败“测试”**
Run: `docker compose config` expecting error until Dockerfile references exist.

**Step 2: 构建/修复 Dockerfile**
写入多阶段构建安装依赖并复制 `src/`。

**Step 3: 运行 `docker compose config` 验证`docker-compose.yml`。 

**Note:** 本地运行验证和测试前需先通过 `docker compose up -d` 启动 Docker 服务（根据 `.env` 变量），验证完成后再 `docker compose down` 还原环境。

**Step 4: 文档**
在 `docs/deployment.md` 说明 `.env` 变量、`docker compose up -d`、Cloudflare Tunnel 配置思路。

**Step 5: 提交**
Run: `git add Dockerfile docker-compose.yml docs/deployment.md` and commit.

---

Plan complete and saved to `docs/plans/2026-02-05-notion-webhook-tg-notifier-implementation-plan.md`. Two execution options:

1. Subagent-Driven (this session) – run tasks one-by-one with review, using `superpowers:subagent-driven-development`.
2. Parallel Session (separate) – start new session/worktree with `superpowers:executing-plans` for batch execution.

Which approach？
