# 课 1 · init（仓库初始化）

> 状态：🔄 进行中 · 开始于 2026-12-08 23:02
> 总纲：[00-课程总纲.md](00-课程总纲.md) ｜ 进度：[ROADMAP.md](../ROADMAP.md) ｜ 章任务卡：[01-地基.md](01-地基.md)
> 环境基线：git 2.53.0（`init.defaultBranch` 未配置，默认 `master`）、Python 3.14.4

## 讲解

### 1. init 在做什么

Git 仓库 = **工作区 + `.git` 元数据目录**。`git init` 只创建 `.git` 骨架：

- 不提交任何东西；
- 不跟踪任何文件；
- 不产生 commit，也不产生分支文件。

运行后，当前目录成为工作区；之后所有命令都通过 `.git/` 找对象、引用和配置。

空仓库里，`HEAD` 指向一个**还不存在的分支**——这叫 **unborn branch**。所以真 git 的 `git status` 会说 `No commits yet on master`，`git log` 以 128 退出。

### 2. `.git` 目录逐项（本机 git 2.53 实测）

```text
.git/
├── HEAD
├── config
├── description
├── hooks/            # 真 git 放 14 个 *.sample 模板；我们不放
├── info/
│   └── exclude
├── objects/
│   ├── info/
│   └── pack/
└── refs/
    ├── heads/        # 分支指针，空
    └── tags/         # 标签指针，空
```

逐项：

- **`HEAD`**：文本 `ref: refs/heads/master\n`。它指向 `refs/heads/master`，但该文件此时不存在——unborn branch；第一次 commit 才会创建 `refs/heads/master`。
- **`config`**：仓库级配置。真 git 2.53 的内容是（Tab 缩进）：
  ```ini
  [core]
  	repositoryformatversion = 0
  	filemode = true
  	bare = false
  	logallrefupdates = true
  ```
  `filemode = true` 表示在 Linux 上记录文件的可执行位。
- **`objects/`**：对象库。课 2 开始往 `objects/xx/yyyy...` 写 blob；`info/`、`pack/` 是辅助目录，现在空着。
- **`refs/heads/`**：分支。一个分支就是一个文件，内容是 commit hash；现在空。
- **`refs/tags/`**：标签，现在空。
- **`description`**：给 gitweb 看的仓库描述；默认文本是 `Unnamed repository; edit this file 'description' to name the repository.`。
- **`info/exclude`**：仓库本地的忽略规则，作用类似 `.gitignore`，但不进版本库。真 git 放一段注释模板；我们放空文件也能工作。
- **`hooks/`**：钩子脚本目录。真 git 放 14 个 `.sample`；它们只是模板，不影响仓库功能，我们建空目录。
- **没有 `index`**：暂存区文件在第一次 `add` / `status` 时才出现（课 6/7）。
- **没有 `logs/`**：reflog 在第一次引用更新后才出现。

真 git 2.53 实测对照：

| 检查 | 结果 |
|---|---|
| 顶层条目 | `HEAD config description hooks info objects refs`（没有 `branches/`、`index`、`logs/`） |
| `git symbolic-ref HEAD` | `refs/heads/master` |
| `git status --porcelain` | 空输出，退出 0 |
| `git fsck` | 退出 0（提示“无默认引用”） |
| `git log` | 退出 128：当前分支尚无提交 |
| 重复 `git init` | 退出 0，输出“重新初始化已存在的 Git 仓库” |
| `git init nested/deep` | 自动创建父目录，退出 0 |
| 默认分支 | 未配置 `init.defaultBranch` 时用 `master`；git 在 stderr 提示 3.0 将改为 `main` |

### 3. 本课实现范围

**必须创建**（后续课程依赖）：

- `.git/HEAD`，内容恰好 `ref: refs/heads/master\n`
- `.git/config`，`[core]` 段与真 git 一致
- `.git/objects/info/`、`.git/objects/pack/`
- `.git/refs/heads/`、`.git/refs/tags/`

**为布局一致而创建**：

- `.git/description`（默认文本）
- `.git/info/exclude`（空文件即可；与真 git 的注释模板差异属外观差异）
- `.git/hooks/`（空目录；不抄 `.sample`）

**不创建**：

- `.git/index`（课 6 才有）
- `.git/logs/`（reflog 以后再说）
- `.git/branches/`（现代 git 也没有）

默认分支本课固定 `master`，和这台机器的真 git 对齐。以后可以读 `init.defaultBranch` 配置，本课不做。

### 4. CLI 契约

| 输入 | 行为 | stdout | stderr | 退出码 |
|:---|:---|:---|:---|:---:|
| `./chase init` | 在当前目录创建 `.git` | `Initialized empty ChaseGit repository in /abs/path/.git/` | – | 0 |
| `./chase init <dir>` | 目录不存在则创建（含父目录），在其中 init | 同上 | – | 0 |
| `./chase init`（已有 `.git` 目录） | 重新初始化，保留已有文件 | `Reinitialized existing ChaseGit repository in /abs/path/.git/` | – | 0 |
| `./chase init <file>` | 目标是文件 | – | `chase: <path> is not a directory` | 1 |
| `./chase init <dir>`，`.git` 是文件 | 不支持（worktree 以后） | – | `chase: <path>/.git is not a directory` | 1 |
| 权限不足 | 创建失败 | – | `chase: ...` | 1 |

约定：

- 成功消息用**绝对路径**，结尾 `.git/`。
- 运行时错误返回 1；argparse 的用法错误仍是 2。
- `init` 不要求当前目录已有仓库；它可以在任意目录创建。
- 重初始化**不能覆盖** `HEAD` / `config`；缺失的骨架可以补齐，做到幂等。
- 输出是英文、`chase` 前缀；不要求和真 git 的本地化输出逐字一致——**仓库格式兼容**才是目标。

### 5. 代码结构

建议新增：

```text
chasegit/
├── cli.py              # 注册 init 子命令
└── commands/
    ├── __init__.py
    └── init.py         # cmd_init(args) -> int
```

- `cli.py`：`from .commands.init import cmd_init`；注册 `sub.add_parser("init", help="Create an empty ChaseGit repository")`；加位置参数 `path`（`nargs="?"`，默认 `.`）；`set_defaults(func=cmd_init)`。
- `main`：课 0 还没有命令；本课在 `args.command is not None` 时改成 `return args.func(args)`。
- `commands/init.py`：只做 init；路径用 `pathlib.Path`。
- 错误信息统一 `chase: ...` 到 stderr，返回 1。

不要求照抄结构，但“命令一个模块、cli 只分发”这个分层要保持。

### 6. 测试怎么设计

用 `unittest` + `tempfile.TemporaryDirectory()`，所有 init 测试都指向临时目录，**绝不在项目根目录跑 `chase init`**。

建议用例：

1. **空目录 init**：`.git` 存在；`HEAD` / `config` 精确匹配；`objects/{info,pack}`、`refs/{heads,tags}`、`info/`、`hooks/` 存在；`index` 不存在。
2. **真 git 互操作**：`git -C <tmp> symbolic-ref HEAD` → `refs/heads/master`；`git -C <tmp> status --porcelain` 退出 0；`git -C <tmp> fsck` 退出 0。
3. **重复 init**：退出 0；stdout 含 `Reinitialized`；先往 config 追加一段自定义配置，重跑后仍在。
4. **`init <dir>`**：目录不存在时创建；`a/b/c` 这种多级路径也能创建。
5. **错误**：目标是文件 → 退出 1，stderr 含 `not a directory`；目标是目录但 `.git` 是文件 → 退出 1。
6. **不创建 index/logs**：init 后断言它们不存在（跑真 git 前断言，因为 `git status` 可能自己创建 index）。

与真 git 的对照：在另一个临时目录跑 `git init`，比较顶层条目、`HEAD`、`config`；允许差异：hooks 的 14 个 `.sample`、`info/exclude` 的注释内容。

运行：

```bash
python3 -m unittest discover -s tests -v
```

### 7. 常见坑

- 在项目根目录测试 `chase init` → 会把课程仓库重初始化。测试一律用临时目录。
- `path` 默认 `.`；用 `Path(args.path).resolve()` 得到绝对路径再操作。
- 先判断“路径存在且是文件”，再 `mkdir`；`mkdir(parents=True, exist_ok=True)` 处理多级目录。
- `.git` 存在但为**文件**（worktree 场景）要报错，别当目录处理。
- 重初始化不要覆盖 `HEAD` / `config`；只补缺失骨架。
- `HEAD` 结尾要有换行；`config` 用 Tab 缩进，和真 git 对齐。
- 成功消息走 stdout；错误走 stderr；运行时错误退出 1，别占用法错误 2。
- 不要在 init 里创建 index。
- 输出用绝对路径，测试不受 cwd 影响。
- 真 git 输出是本地化中文；不要拿 stdout 文案和真 git 逐字比。

### 8. 本课积木

1. `cli.py` 注册 `init` 子命令，`main` 分发到 `args.func(args)`。
2. `commands/init.py`：解析 `path`，创建/校验目录。
3. 写 `.git` 骨架（HEAD / config / objects / refs / info / hooks / description）。
4. 重初始化幂等。
5. 错误处理与退出码。
6. 测试：空目录、真 git 互操作、重初始化、错误。

## 目标

实现 `chase init`：创建真 git 能识别的最小仓库骨架；支持路径参数、重复初始化和清晰错误。

## 步骤

- [ ] 新增 `commands/` 包与 `init.py`；`cli.py` 注册子命令并分发
- [ ] 实现 init 骨架（HEAD / config / objects / refs / info / hooks / description）
- [ ] 支持 `init [path]`、多级目录创建、重复 init 幂等
- [ ] 错误处理（路径是文件、`.git` 是文件、权限）
- [ ] 冒烟测试（空目录 / 真 git 互操作 / 重初始化 / 错误）
- [ ] 提交并更新文档

## 验收（可执行）

- [ ] 在临时目录 `./chase init <tmp>` 后，目录布局与真 git 对照，差异能解释
- [ ] `git -C <tmp> symbolic-ref HEAD` → `refs/heads/master`
- [ ] `git -C <tmp> status --porcelain` 退出 0；`git -C <tmp> fsck` 退出 0
- [ ] 重复 init 输出 `Reinitialized`，config 里的自定义行保留
- [ ] 错误用例退出 1，stderr 有 `chase:` 前缀
- [ ] `python3 -m unittest discover -s tests -v` 全绿
- [ ] 我 review 通过
- [ ] 你写心得并确认本课完成

## 约束

- 仅标准库；不引入第三方依赖
- 不创建 `index` / `logs/`
- 不复制 git 的 14 个 sample hooks
- 不在课程仓库根目录执行 init 测试
- 运行时错误返回 1；argparse 用法错误仍为 2

## 卡住时

先自己挣扎 15 分钟；提问带上「期望 vs 实际 + 你的猜测」。

## 变更记录

| 时间 | 内容 |
|---|---|
| 2026-12-08 23:02 | 课 1 讲义与任务卡单开；含真 git 2.53 实测布局、CLI 契约、代码结构、测试设计 |
