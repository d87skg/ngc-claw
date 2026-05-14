明白了，你想发布 **v0.1.1**（可能是对 v0.1.0 的修订版，或者就是第一次正式发布）。下面我给出**完整的操作步骤**，从打 tag、写 Release Notes，到构建二进制并上传到 GitHub。

---

## 第一步：确认版本号

如果你之前从未发布过，建议直接使用 **v0.1.0**（语义化版本：主版本.次版本.补丁版本）。  
如果你想跳过 v0.1.0，直接发布 v0.1.1，也没问题。下面以 **v0.1.1** 为例，你也可以替换成 v0.1.0。

```bash
# 假设你当前在项目根目录，所有修改已提交
git add .
git commit -m "Phase 1 final: crash recovery, pressure test, docs"
git tag v0.1.1
git push origin main --tags
```

> 注意：如果你使用的是 VS Code 或 Git GUI，也可以用界面操作打 tag。

---

## 第二步：编写 Release Notes

在项目根目录创建一个文件 `RELEASE_NOTES_v0.1.1.md`，内容如下（你可以根据实际情况修改）：

```markdown
# NGC-Claw v0.1.1 Release Notes

发布日期：2026-05-13

## 🎯 核心定位
本地安全 Agent Runtime —— AI 时代的可信执行层。  
类似 BusyBox / SQLite / OpenSSH，而不是另一个 AI 应用。

## ✨ 新增功能
- **Typed Tools 首批实现**：`read_file`, `write_file`, `shell`（受限白名单）, `http_get`
- **Replay 日志系统**：会话可完整记录、可审计
- **崩溃恢复**：进程意外终止后，重启自动加载最近会话
- **本地沙箱**：工作目录边界限制，shell 命令默认禁止管道/重定向

## 🐛 已知限制
- Windows 下的沙箱隔离较宽松（依赖 Job Object，未启用完整 seccomp）
- 不支持多 Agent 或自主递归调用（单轮 Tool use）
- 当前仅支持小米 MiMo API（OpenAI 兼容），其他厂商需手动配置 base_url
- 工具输出最多截断 8000 字符

## 📦 安装方式

### 从源码编译（推荐）
```bash
git clone https://github.com/你的用户名/ngc-claw.git
cd ngc-claw
cargo build --release
# 二进制位于 target/release/ngc-claw (Linux/macOS) 或 target/release/ngc-claw.exe (Windows)
```

### 直接下载二进制
访问 [Releases](https://github.com/d87skg/ngc-claw/releases/tag/v0.1.1) 下载对应平台的压缩包，解压后直接运行。

## 🚀 快速开始

1. 设置环境变量（或写入 `.env` 文件）：
   ```bash
   export CLAW_API_KEY="tp-你的key"
   export CLAW_MODEL="mimo-v2.5-pro"   # 可选，默认就是这个
   ```

2. 运行：
   ```bash
   ./ngc-claw
   ```

3. 在提示符下输入消息，例如：
   ```
   > 列出当前目录的文件
   ```

4. 退出：输入 `/quit`

## 📖 文档
- [用户指南](docs/USER_GUIDE.md)
- [工具列表](docs/TOOLS.md)
- [路线图](ROADMAP.md)

## ✅ 测试状态
- 压力测试：100 条消息，内存增长 <20%，无崩溃
- 崩溃恢复：模拟 kill -9 后重启，会话完整恢复
- 平台支持：Windows 10/11, Ubuntu 22.04, macOS Ventura 已验证

## 🙏 贡献
欢迎提交 Issue 和 PR，请遵守 SPEC 兼容性要求。
```

---

## 第三步：构建跨平台二进制（可选但强烈推荐）

如果你想让用户直接下载可执行文件，需要构建 Windows / Linux / macOS 的二进制。在项目根目录执行：

### Windows (当前机器)
```bash
cargo build --release
# 输出：target/release/ngc-claw.exe
```

### Linux (需要交叉编译或另一台机器)
```bash
# 安装 mingw 或使用 cross 工具链
cargo build --target x86_64-unknown-linux-gnu --release
# 或直接用 Linux 机器编译
```

### macOS (Intel + Apple Silicon)
```bash
# Intel
cargo build --target x86_64-apple-darwin --release
# Apple Silicon
cargo build --target aarch64-apple-darwin --release
```

如果你没有多平台环境，可以在 GitHub Actions 上配置自动构建（推荐）。但首次发布可以只提供 **Windows 版** 和 **Linux 版**（用同一台 Ubuntu 或 WSL 编译）。

将每个二进制单独压缩：
```bash
# Windows
zip ngc-claw-windows-x64.zip target/release/ngc-claw.exe

# Linux (假设在 Ubuntu 上编译)
tar -czf ngc-claw-linux-x64.tar.gz -C target/release ngc-claw
```

---

## 第四步：上传到 GitHub Release

### 方法一：使用 GitHub CLI（gh）

```bash
# 安装 gh 后
gh release create v0.1.1 \
  --title "NGC-Claw v0.1.1" \
  --notes-file RELEASE_NOTES_v0.1.1.md \
  ngc-claw-windows-x64.zip \
  ngc-claw-linux-x64.tar.gz
```

### 方法二：网页手动上传

1. 访问你的 GitHub 仓库 → `Releases` → `Create a new release`
2. Tag 选择 `v0.1.1`，标题填写 `NGC-Claw v0.1.1`
3. 把 `RELEASE_NOTES_v0.1.1.md` 的内容复制到描述框
4. 上传压缩包（拖拽或点击选择）
5. 点击 `Publish release`

---

## 第五步：验证发布

- 检查 Release 页面是否有 tag 和二进制文件
- 下载二进制运行一次，确保没问题
- 在项目 README 中更新 “版本” 徽章（可选）

---

## 如果你还没有 GitHub 仓库或想先本地测试

可以先用 `git tag v0.1.1` 创建本地 tag，然后执行 `cargo build --release`，把二进制和 release notes 打包成一个 zip，手动分发给测试用户。等正式公开时再推送到 GitHub。

---

## 总结命令清单（假设你在 Windows 上，想发布 Windows 版）

```powershell
# 1. 提交所有更改
git add .
git commit -m "Release v0.1.1"
git tag v0.1.1
git push origin main --tags

# 2. 编译
cargo build --release

# 3. 打包
Compress-Archive -Path target/release/ngc-claw.exe -DestinationPath ngc-claw-windows-x64.zip

# 4. 创建 release notes (手动编辑好文件)
# 5. 在 GitHub 网页上创建 Release 并上传 zip
```

