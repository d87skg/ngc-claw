# NGC-Claw Runtime Spec v0.1.0

> 本地优先的安全 Agent Runtime —— BusyBox for AI

---

## 1. 设计哲学

- **单二进制**：一个文件，双击运行
- **本地优先**：数据不出境，SQLite 本地持久化
- **BusyBox 哲学**：极小核心，强边界，不追求功能数量
- **Runtime-first**：CLI 优先，GUI 只能包裹 Runtime，不能修改
- **Spec 冻结**：v0.1 期间协议不变，所有验证资产基于此

---

## 2. Message Schema

### 2.1 基础消息

```json
{
  "role": "user | assistant | tool",
  "content": "string",
  "metadata": {
    "timestamp": "ISO8601",
    "session_id": "uuid",
    "turn_index": "integer"
  }
}
```

### 2.2 Tool 消息（严格格式）

```json
{
  "role": "tool",
  "content": {
    "tool_call_id": "string",
    "tool_name": "string",
    "status": "success | error | timeout | blocked",
    "output": {
      "mime": "text/plain",
      "encoding": "utf-8",
      "body": "string",
      "size_bytes": 12345,
      "truncated": true,
      "truncated_at": 8000
    },
    "timing": {
      "started_at": "ISO8601",
      "duration_ms": 45
    }
  }
}
```

### 2.3 Assistant 带 tool_calls

```json
{
  "role": "assistant",
  "content": "string | null",
  "tool_calls": [
    {
      "id": "string",
      "type": "function",
      "function": {
        "name": "string",
        "arguments": "object"
      }
    }
  ]
}
```

---

## 3. Execution Lifecycle

```
[INIT]
  ↓
[LOAD_CONFIG] ──→ Exit Code 2
  ↓
[CONNECT_MEMORY] ──→ Exit Code 3
  ↓
[AWAIT_USER_INPUT]
  ↓
[BUILD_CONTEXT] ──→ max_turns + max_context_chars 截断
  ↓
[LLM_CALL] ──→ 网络超时 60s，Exit Code 4/5
  ↓
[STREAM_OUTPUT]
  ↓
[CHECK_FINISH_REASON]
  ├── "stop" → [STORE_ASSISTANT] → [AWAIT_USER_INPUT]
  ├── "tool_calls" → [EXECUTE_TOOLS] → [SECOND_LLM_CALL] → [STORE_ASSISTANT]
  └── 其他 → [ERROR_RECOVER]

[INTERRUPT]
  ├── Ctrl+C 在 LLM 流式中 → 取消请求，不存 assistant
  ├── Ctrl+C 在 Tool 执行中 → SIGKILL，记录 interrupted
  └── Ctrl+C 在 idle → 优雅退出，关闭 WAL
```

---

## 4. Tool Contract

| 约束 | 值 |
|------|-----|
| timeout | 30s |
| output limit | stdout 8000 chars |
| 禁止后台进程 | `kill_on_drop(true)` |
| 禁止 shell 元字符 | `\|` `>` `<` `&&` `\|\|` `;` `` ` `` `$()` |
| 路径边界 | 工作目录内，禁止 `..` |
| 网络边界 | 禁止 localhost/127.x/192.168.x/10.x/172.x |
| Symlink | `O_NOFOLLOW` 阻止跟随 |

---

## 5. Memory Contract

| 约束 | 值 |
|------|-----|
| 存储 | 单 SQLite 文件，`journal_mode=WAL` |
| 表 | `history(id, role, content, tool_calls, created_at)` |
| 滑动窗口 | `max_turns` 条消息 |
| 字符预算 | `max_context_chars`，从最新消息向前累加 |
| 清理 | `DELETE ... WHERE id NOT IN (SELECT id ... LIMIT ?)` |

---

## 6. Exit Code Contract

| Code | Meaning | 触发条件 |
|------|---------|---------|
| 0 | Success | 正常退出 |
| 2 | ConfigError | 配置文件缺失/格式错误 |
| 3 | SqliteError | 数据库损坏/WAL 失败 |
| 4 | LlmAuthError | API 401/403 |
| 5 | NetworkTimeout | LLM 请求 >60s |
| 6 | Interrupted | SIGINT/Ctrl+C |
| 7 | ToolSandboxViolation | 路径逃逸/SSRF/Shell 注入 |
| 8 | ToolExecutionError | 工具执行失败（非安全类） |
| 9 | Unknown | 未分类 |

---

## 7. Replay Log Contract

- **路径**：`~/.local/share/claw/sessions/YYYY-MM-DD/{session-id}.jsonl`
- **格式**：每行一个 JSON，按时间顺序追加
- **字段**：`ts` (RFC3339), `session` (UUID), `event`, `payload`
- **事件类型**：`session_start`, `user_input`, `llm_request`, `llm_delta`, `llm_response`, `tool_call`, `tool_result`, `interrupt`, `session_end`
- **保证**：crash 后文件不损坏（逐行 flush）
- **上限**：单文件 100MB，超限静默丢弃

---

## 8. Tool Safety Roadmap

### v0.1 (Current)
- `shell` 基于白名单 + shlex + 禁止元字符
- 承认：python/node/git 仍可能通过 `-c`/`-e` 绕过
- 缓解：timeout + output limit + audit log

### v0.2 (Planned)
- 逐步用 typed native tools 替代 shell wrappers
- `fs.read` / `fs.write` / `fs.list` / `fs.search`
- `git.status` / `git.diff` / `git.log`
- `process.exec(binary, args)`（无 shell 解析）
- `shell` 标记为 `unsafe`，默认禁用

### v0.3 (Future)
- seccomp / landlock / pledge 级系统沙箱
- 文件系统 namespace

---

## 9. 已知限制（v0.1.0）

- 无 GUI
- 无 MCP
- 无 Browser Automation
- 无多 Agent
- 无向量搜索 / RAG
- 无 Plugin 系统
- 无 Cloud Sync
- 无语音 / OCR

---

## 10. 验证资产

| 资产 | 位置 | 用途 |
|------|------|------|
| 压力测试 | `STRESS_TEST.md` | 20 项边界测试 |
| 真实任务 | `TASK_TEST.md` | 12 项实际工作验证 |
| 示例集 | `examples/` | 5 个可运行场景 |
| Golden Corpus | `tests/replays/` | 协议回归测试 |
| Crash Test | `scripts/crash_test.sh` | 崩溃恢复验证 |
| Soak Test | `scripts/soak_test.sh` | 24h 稳定性测试 |

---

*Spec frozen at v0.1.0. No schema changes until v0.2.*
