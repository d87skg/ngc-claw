# NGC-Claw 进化路线图 (2026 → 2032)

> **定位**：Local Secure Agent Runtime —— AI 时代的可信执行层  
> **核心哲学**：克制本身就是架构能力。BusyBox 而非 Kubernetes。  
> **长期目标**：成为 LLM Operating Substrate —— AI 执行层的 SQLite / OpenSSH / systemd。

---

## 目录

- [Phase 1: Runtime Core 冻结期 (2026)](#phase-1)
- [Phase 2: Typed Runtime 时代 (2026-2027)](#phase-2)
- [Phase 3: Embedded Runtime 生态 (2027-2028)](#phase-3)
- [Phase 4: Trusted Execution Layer (2029+)](#phase-4)
- [Runtime ABI 战略](#runtime-abi-战略)
- [Policy Engine 战略](#policy-engine-战略)
- [Replay Integrity & 可验证性](#replay-integrity--可验证性)
- [生态纪律](#生态纪律)
- [Non‑Negotiables（不可妥协原则）](#non-negotiables不可妥协原则)
- [技术路线图](#技术路线图)
- [商业路线图](#商业路线图)
- [护城河分析](#护城河分析)
- [战略禁忌](#战略禁忌)
- [附录：参考系](#附录参考系)

---

<a name="phase-1"></a>
## Phase 1: Runtime Core 冻结期 (2026)

### 目标

> 形成不可轻易破坏的 Runtime Contract。

不是产品。是 **Runtime Engine**。  
类比：SQLite / BusyBox / curl / tmux。

### 核心原则（永久不变）

| 原则 | 定义 | 禁止 |
|------|------|------|
| **单 Agent Loop** | User → LLM → Tool → LLM，最多一轮 Tool | autonomous swarm / recursive planning / DAG |
| **单线程逻辑语义** | 外部表现为 deterministic lifecycle | 内部 async 不可暴露为并发语义 |
| **Runtime First** | GUI/MCP/Remote 永远是 wrapper/adapter/transport | 核心 Runtime 不依赖任何 UI |
| **本地优先** | 默认 local memory / replay / sqlite / config | 不是 SaaS‑first |

### v0.x 里程碑

#### v0.1 (当前) — Runtime Contract 冻结

- [x] Message Schema 稳定
- [x] Tool Contract 定义
- [x] Replay Log 协议
- [x] Exit Code 语义
- [x] Interrupt 语义
- [x] 压力测试通过
- [x] 崩溃恢复验证

**状态**：SPEC.md 已冻结，不改。

#### v0.2 — 去 Shell 化（关键转折点）

**目标**：从 "AI shell wrapper" 变成 "真正 Runtime"。

**新增**：
- `fs.read` / `fs.write` / `fs.list` / `fs.search`
- `git.status` / `git.diff` / `git.log`
- `process.exec(binary, args)` — 无 shell 解析

**废弃**：
- `shell("grep ...")` 标记为 `unsafe`，默认禁用

**意义**：

| 能力 | shell | typed tool |
|------|-------|-------------|
| 可审计 | 差 | 强 |
| 可 replay | 弱 | 强 |
| 可权限控制 | 差 | 强 |
| 可 sandbox | 差 | 强 |
| 结构化日志 | 差 | 强 |

#### v0.3 — 系统级沙箱

| 平台 | 技术 |
|------|------|
| Linux | landlock / seccomp / openat2 |
| BSD/macOS | pledge / sandbox‑exec |
| Windows | Job Object / restricted token |

### Phase 1 禁忌（严格禁止）

- ❌ Plugin Marketplace
- ❌ Multi‑Agent
- ❌ Visual Workflow
- ❌ Browser Automation
- ❌ Cloud Sync
- ❌ Long‑term Memory Graph
- ❌ Agent Swarm

> 这些会毁掉 Runtime Discipline。

---

<a name="phase-2"></a>
## Phase 2: Typed Runtime 时代 (2026-2027)

### 核心变化：Tool 不再是字符串

从：
```json
{ "command": "git status" }
```
变成：
```json
{
  "tool": "git.status",
  "args": { "repo": "." }
}
```

### Runtime 开始变成"协议"

自然演化出：
- **Claw Tool Protocol** (类似 LSP / MCP / OCI runtime)

### 真正壁垒：Runtime Reliability

- deterministic replay
- timeout cleanup
- process isolation
- crash recovery
- audit log
- typed execution

> 不是模型。是可靠性。

---

<a name="phase-3"></a>
## Phase 3: Embedded Runtime 生态 (2027-2028)

### 商业化真正开始

**产品形态变化**：
```text
claw CLI → Embedded Runtime SDK
```

**嵌入方**：
- IDE
- 企业系统
- 内网平台
- 信创桌面
- 工控终端

### 商业模式

| 模式 | 客户 | 形态 |
|------|------|------|
| **OEM Runtime** | 软件厂商 | 嵌入自有产品 |
| **私有部署** | 金融/政务/医疗/制造 | 单二进制交付 |
| **Agent Appliance** | 边缘场景 | AI 运维盒子 / 内网终端 / 工控节点 |

### 国内机会窗口

**Rust + 单二进制 + ARM** 形成巨大优势：
- 信创
- 国产 CPU (飞腾/鲲鹏/龙芯/兆芯)
- 内网
- ARM
- 离线

### 最重要的事：Runtime Compatibility

类似 POSIX / OCI / SQLite format —— 一旦形成标准，难以替换。

---

<a name="phase-4"></a>
## Phase 4: Trusted Execution Layer (2029+)

### 终局定位

像：
- systemd
- OCI runtime
- SQLite
- OpenSSH

### 最终价值：可信 AI 执行

企业真正怕的是：
> "Agent 到底干了什么？"

最终卖的：
- auditability
- replayability
- reproducibility
- policy enforcement
- local execution trust
- tamper evidence

### 最终形态

```
Claw Runtime
├── Claw Tool Protocol
├── Claw Replay Format
├── Claw Policy Engine
└── Claw Runtime ABI (v1.0)
```

形成 **AI Runtime Stack**。

---

<a name="runtime-abi-战略"></a>
## Runtime ABI 战略

### 原则

Claw Runtime 必须保证：
- v1.x replay log 可被未来版本读取
- v1.x tool protocol 向后兼容
- v1.x message schema 不破坏旧客户端

### 禁止

- 任意修改 JSON 字段语义
- tool result schema breaking change
- replay log format 重写
- memory schema 无 migration

### 要求

所有协议修改必须：
- bump schema version
- 提供 migration
- 提供 compatibility note

> 一旦企业开始存 replay log，你就不能再随便改格式了。  
> SQLite 最值钱的地方不是功能，而是 20 年前的 sqlite 文件今天还能打开。

---

<a name="policy-engine-战略"></a>
## Policy Engine 战略

### 定位

Policy Engine 是 Runtime 的核心组成部分，不是权限系统。

而是：
- capability control（能力控制）
- execution boundary（执行边界）
- compliance layer（合规层）
- audit policy（审计策略）

### 示例

```hcl
allow:
  - fs.read("./docs/**")
  - git.status

deny:
  - network.*
  - process.exec("curl")
```

### 未来演化

在 v0.7 明确：
```markdown
Policy Engine = Runtime 的内核模块
- 声明式规则
- 可动态加载
- 可审计
- 可 replay
```

避免后期变成“工具白名单 hardcode 地狱”。

---

<a name="replay-integrity--可验证性"></a>
## Replay Integrity & 可验证性

### 问题

未来企业一定会问：
> “这个 log 能证明没被改过吗？”

### 解决方案

Phase 4 必须加入：

```markdown
Replay Integrity

- hash chain (session level)
- signed session (Ed25519)
- append‑only mode
- optional remote attestation (TPM / SGX)
```

### 最终产物

自然演化出：
```text
Agent Execution Receipt
```

类似：
- 区块链交易的 Merkle proof
- 但用于 AI 执行轨迹

> 这开始接近“AI 到底执行了什么”的可信证明。

---

<a name="生态纪律"></a>
## 生态纪律

### 原则

Claw **不主动**构建：
- plugin marketplace
- agent app store
- workflow cloud
- prompt sharing platform

### 原因

生态会反向绑架 Runtime Stability：

- 一旦 marketplace 形成，插件兼容性会锁死 Runtime 演进
- 第三方代码无法保证与核心 Runtime 同样的纪律
- 安全、审计、replay 都会被破坏

### 允许的生态

仅限：
- 官方工具集（typed tools）
- 企业自签名策略（policy）
- 社区贡献 replay 分析工具（只读，不写）

> 稳定性 > 新功能  
> Compatibility > Ecosystem Expansion

---

<a name="non-negotiables不可妥协原则"></a>
## Non‑Negotiables（不可妥协原则）

以下原则永久不可破坏：

1. **Runtime 可离线运行** —— 不依赖任何云端服务
2. **Runtime 不依赖 GUI** —— CLI 第一，GUI 是 adapter
3. **Replay Log 必须可读** —— 纯文本 / JSON，不加密（除非企业要求）
4. **单二进制优先** —— 部署即复制
5. **本地优先** —— 所有状态默认存在本地
6. **Typed Tool 优先于 Shell** —— shell 只用于 legacy escape hatch
7. **Compatibility 高于 Feature Velocity** —— 破坏性变更需 3 个版本过渡
8. **Auditability 高于 Agent Intelligence** —— 清楚做了什么比做得聪明更重要
9. **Runtime Stability 高于 Ecosystem Expansion** —— 先稳定，后生态（甚至永远不做生态）
10. **明确拒绝 Autonomous Recursive Agents** —— 只做单轮或有限轮 tool call，不自主规划

> 这个列表是未来“防止路线漂移”的核心宪章。

---

## 技术路线图

| 版本 | 时间 | 技术重点 | 状态 |
|------|------|---------|------|
| v0.1 | 2026 Q2 | Runtime Freeze — SPEC 冻结 | 🟢 当前 |
| v0.2 | 2026 Q3 | Typed Tools — 去 shell 化 | 🔵 计划 |
| v0.3 | 2026 Q4 | Sandbox — 系统级隔离 | ⚪ 未来 |
| v0.4 | 2027 Q1 | Replay & Recovery — 崩溃恢复 | ⚪ 未来 |
| v0.5 | 2027 Q2 | Embedded SDK — 可嵌入 | ⚪ 未来 |
| v0.6 | 2027 Q4 | Remote Runner — 远程执行 | ⚪ 未来 |
| v0.7 | 2028 Q2 | Policy Engine — 策略引擎 | ⚪ 未来 |
| v0.8 | 2028 Q4 | Replay Integrity — 防篡改链条 | ⚪ 未来 |
| v1.0 | 2029+ | Stable Runtime ABI — 稳定接口 | ⚪ 终局 |

---

## 商业路线图

### 第一阶段（现在）：证明 Runtime 稳定
- 目标：不是赚钱，是验证
- 动作：开源 + 社区验证 + 企业 POC

### 第二阶段：小规模私有部署
- 客户：小团队 / 开发工具 / 内网自动化
- 收入：定制化 + 技术支持

### 第三阶段：OEM + Embedded
- 客户：软件厂商 / 信创集成商 / 工控厂商
- 收入：Runtime 授权 + 定制开发

### 避免的路线
- ❌ 消费级 AI 助手（红海 / 获客贵 / 留存差 / 模型成本高）
- ❌ SaaS 订阅（国内订阅习惯弱 / 合规复杂）

---

## 护城河分析

| 护城河 | 稀缺性 | 复制难度 |
|--------|--------|---------|
| **Runtime Stability** | 极高 | 需要长期积累 |
| **Replayability** | 极高 | 架构级设计，后期难补 |
| **Deterministic Tool Layer** | 高 | 需要 Typed Tool 生态 |
| **本地化 + ARM + 单二进制** | 高 | 技术栈选择，Rust 优势 |
| **Runtime Compatibility (ABI)** | 极高 | 一旦形成标准，网络效应 |
| **Policy & Auditability** | 高 | 企业合规刚需 |
| **Replay Integrity** | 中高 | 可被复制，但需要信任基础 |

> 不是 prompt。不是 model。不是 UI。

---

## 战略禁忌（永久）

未来六年，你会不断被诱惑去做：

| 诱惑 | 为什么危险 |
|------|-----------|
| Agent IDE | 分散 Runtime 精力，进入 Cursor 红海 |
| Workflow Builder | 复杂度爆炸，变成 another platform |
| Multi‑Agent Platform | 伪需求，90% 企业不需要 |
| Cloud Agent | 违背本地优先，合规风险 |
| Browser Agent | 极不稳定，企业不刚需 |
| Plugin Marketplace | 生态失控，安全不可控 |

**记住**：
> 你真正值钱的东西，恰恰不是这些。  
> 而是："一个可信、稳定、可审计、可 replay、可验证的 Agent Runtime。"

---

## 附录：参考系

| 类比 | 我们对应的层 |
|------|-------------|
| Docker | AI Runtime |
| BusyBox | Agent Tool Runtime |
| SQLite | Local AI Execution Layer |
| tmux | 本地 AI 会话控制 |
| systemd | AI task lifecycle |
| OpenSSH | 安全默认值 |
| POSIX / OCI | Runtime ABI / Compatibility |

---

*路线图版本：v1.0*  
*冻结日期：2026-05-13*  
*下次评审：v0.2 发布时*