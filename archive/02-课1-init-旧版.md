# 课 1 · init（仓库初始化）

> 状态：⏸ 暂停（2026-12-10 路线改版审核中；兼容阶段可能复用本讲义）
> 总纲：[00-课程总纲.md](00-课程总纲.md) ｜ 进度：[ROADMAP.md](../ROADMAP.md) ｜ 章任务卡：[01-地基.md](01-地基.md)
> 本课的 git-init 路线暂停；等待 [03-设计优先改版方案.md](03-设计优先改版方案.md) 审核。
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

### 9. 补课：pathlib 与文件操作零基础

> 你反馈没有 Python 文件操作和 pathlib 的经验。这一节只讲 init 用得上的部分；配套四个可运行 demo 在 [`BackgroundKonwledge/pathlib/`](../BackgroundKonwledge/pathlib/)，按顺序跑一遍再动手。
>
> 本机 Python 3.14.4 实测；demo 输出会随运行目录变化，属正常现象。

```bash
cd BackgroundKonwledge/pathlib
python3 demo1.py    # 构造、拼接、resolve
python3 demo2.py    # 判断、stat、遍历
python3 demo3.py    # mkdir、写文件、读文件
python3 demo4.py    # 异常、删除、符号链接、权限
```

#### 9.1 心智模型：Path 是对象，方法分三类

```python
from pathlib import Path
```

- **纯计算，不碰磁盘**：`p / "x"`、`p.parent`、`p.name`、`p.with_suffix(".md")`。路径对象只是字符串的封装，这些操作只返回新对象。
- **查询磁盘**：`p.exists()`、`p.is_file()`、`p.stat()`。
- **修改磁盘**：`p.mkdir()`、`p.write_text()`、`p.unlink()`。

`Path` 是不可变对象：`p / "x"` 返回新 Path，不修改 `p`。在 Linux 上 `Path(...)` 实际造出的是 `PosixPath`，代码里统一写 `Path` 即可。

#### 9.2 构造、拼接、取零件

```python
from pathlib import Path

Path("a") / "b"                  # a/b
Path("a") / Path("b") / "c.txt"  # a/b/c.txt
Path("/tmp") / "x"               # /tmp/x
Path("/tmp") / "/etc"            # /etc  ← 右边是绝对路径时，左边被丢掉
Path("a") / "b" == Path("a/b")   # True
Path("a") == "a"                 # False ← Path 和 str 不相等
```

取零件的常用属性：

```python
q = Path("/usr/bin/python3")
q.parts      # ('/', 'usr', 'bin', 'python3')
q.name       # 'python3'       最后一段
q.stem       # 'python3'       去掉后缀的最后一段
q.suffix     # ''              最后一个后缀；'archive.tar.gz' 是 '.gz'
q.parent     # /usr/bin
q.with_name("python")      # /usr/bin/python
q.with_suffix(".txt")      # /usr/bin/python3.txt
Path("file").parent        # '.'  ← 不是空字符串
```

两个容易误会的点：

- `Path("a/./b")` → `a/b`：`.` 会被折叠。
- `Path("a/../b")` → `a/../b`：`..` **不会**在构造时折叠；要规整必须 `resolve()`。
- `Path("~")` 就是名字叫 `~` 的目录，不会展开家目录；要展开写 `Path("~/notes").expanduser()`，或用 `Path.home()`。

#### 9.3 绝对路径：`resolve()` vs `absolute()`

| 方法 | 做什么 | 路径不存在时 |
|---|---|---|
| `Path("x").resolve()` | 转绝对路径 + 折叠 `.` / `..` + 解析符号链接 | 可以（默认 `strict=False`） |
| `Path("x").absolute()` | 只在前面接上当前工作目录，不做其它规整 | 可以 |
| `Path("x").resolve(strict=True)` | 同上，但要求路径必须存在 | 抛 `FileNotFoundError` |

```python
Path.cwd()                    # 当前工作目录（绝对路径）
Path.home()                   # 家目录
Path(__file__).resolve().parent   # 本文件所在目录——测试和 demo 常用

rel = Path("plans") / "02-课1-init.md"
rel.absolute()   # 拼上 cwd，保留中间的 .. 和符号链接
rel.resolve()    # 规整后的绝对路径
```

init 里用 `root = Path(args.path).resolve()`：契约要求输出绝对路径，而且后面的检查、创建都在这个绝对路径上做，测试不受 cwd 影响。

注意：`resolve()` 会解析符号链接。如果你给的是一个软链目录，得到的是它指向的真实路径；这是可接受的行为，但心里要有数。

#### 9.4 判断存在与类型

```python
p.exists()      # 存在（或指向存在的目标）
p.is_file()     # 是普通文件
p.is_dir()      # 是目录
p.is_symlink()  # 本身是符号链接（不跟随）
```

- 路径不存在时，四个方法都返回 `False`，不抛异常。
- 断掉的符号链接：`is_symlink()` 为 `True`，`exists()` 为 `False`。
- 权限不足时 `exists()` 可能返回 `False`（本机 3.14 实测）；需要精确异常就调用 `p.stat()`，它会抛 `PermissionError`。所以别拿 `exists()` 当权限检查。

init 的判断顺序（先查文件，再建目录）：

```text
目标路径是普通文件        → 报错 “is not a directory”
目标路径不存在            → mkdir(parents=True)
目标路径是目录，.git 是文件 → 报错（worktree 场景不支持）
目标路径是目录，.git 是目录 → 重初始化
```

“先判断再操作”在本地 CLI 里够用；严格说是 TOCTOU（检查与使用之间状态可能变化），高并发场景才需要直接操作并捕异常。这门课不纠结这个。

#### 9.5 建目录：`mkdir()`

签名：`mkdir(mode=0o777, parents=False, exist_ok=False)`。

| 调用 | 父目录不存在 | 目录已存在 | 同名的是文件 |
|---|---|---|---|
| `p.mkdir()` | `FileNotFoundError` | `FileExistsError` | `FileExistsError` |
| `p.mkdir(parents=True)` | 自动创建 | `FileExistsError` | `FileExistsError` |
| `p.mkdir(exist_ok=True)` | `FileNotFoundError` | 不报错 | `FileExistsError` |
| `p.mkdir(parents=True, exist_ok=True)` | 自动创建 | 不报错 | `FileExistsError` |

`parents=True, exist_ok=True` 就是 `mkdir -p`，重初始化时最省事。`exist_ok=True` **只原谅“同名的是目录”**，不原谅同名文件，也不负责建父目录——这两条 demo3/demo4 都实测了。

`mode` 默认 `0o777`，实际权限再被 umask 削减（本机 umask 002 → 目录 775）。init 不需要自定义权限，git 兼容性也不依赖它。

#### 9.6 写文件：`write_text()` / `write_bytes()`

```python
p.write_text(data, encoding=None, errors=None, newline=None)
p.write_bytes(b"...")
```

- 模式等价于 `open("w")`：**不存在就创建，存在就清空重写**。
- 父目录必须存在，否则 `FileNotFoundError`；路径是目录则 `IsADirectoryError`；权限不足则 `PermissionError`。
- 不传 `encoding` 时用系统默认编码；**仓库格式文件一律显式写 `encoding="utf-8"`**。
- `newline="\n"` 保证写出的就是 LF。Linux 上默认也是 LF，但 Windows 上 `newline=None` 会把 `\n` 翻译成 `\r\n`；写 HEAD 这种要逐字节精确的文件，显式写 `newline="\n"` 是好习惯。
- HEAD 的精确内容：

```python
head.write_text("ref: refs/heads/master\n", encoding="utf-8", newline="\n")
```

- config 用 `\t` 缩进，和真 git 对齐：

```python
config.write_text(
    "[core]\n\trepositoryformatversion = 0\n\tfilemode = true\n"
    "\tbare = false\n\tlogallrefupdates = true\n",
    encoding="utf-8",
    newline="\n",
)
```

- **追加**没有 `write_text(..., mode="a")`；用 `with p.open("a", encoding="utf-8", newline="\n") as f:`。测试里“往 config 追加自定义配置”就靠它。
- 重初始化要保留已有 `HEAD` / `config`，写法是**先判断再写**：

```python
if not head.exists():
    head.write_text("ref: refs/heads/master\n", encoding="utf-8", newline="\n")
```

目录骨架可以用 `mkdir(parents=True, exist_ok=True)` 直接补齐，不需要逐个判断。

#### 9.7 读文件

```python
p.read_text(encoding="utf-8")
p.read_bytes()
```

- 文件不存在 → `FileNotFoundError`。
- 文本模式的通用换行会把 `\r\n` 读成 `\n`；要逐字节精确比较（HEAD、config）用 `read_bytes()`。
- 测试断言示例：

```python
self.assertEqual((git / "HEAD").read_text(encoding="utf-8"),
                 "ref: refs/heads/master\n")
self.assertEqual((git / "HEAD").read_bytes(),
                 b"ref: refs/heads/master\n")
```

两者在 Linux 上都行；`read_bytes` 更严格，能抓出 `\r\n` 和多余空白。

#### 9.8 遍历目录

```python
list(p.iterdir())          # 直接子项，Path 对象
p.glob("*.txt")            # 只在当前层匹配
p.rglob("*.py")            # 递归所有层
```

- `iterdir()` 包含隐藏项（`.git`、`.gitignore`），不排序；**断言前先 `sorted(..., key=str)`**。
- 对文件调用 `iterdir()` → `NotADirectoryError`。
- `p.relative_to(base)` 取相对路径；`p.as_posix()` 统一成正斜杠，跨平台比较时有用。

```python
git = root / ".git"
print(sorted(p.name for p in git.iterdir()))
print(sorted(p.relative_to(git).as_posix() for p in git.rglob("*")))
```

#### 9.9 异常与错误处理

常见异常都是 `OSError` 的子类：

| 异常 | 典型触发 |
|---|---|
| `FileNotFoundError` | 读不存在的文件；`mkdir` 缺父目录 |
| `FileExistsError` | `mkdir` 撞上已存在的目录/文件 |
| `NotADirectoryError` | 把文件当目录用：`file/"child"`、`file.iterdir()` |
| `IsADirectoryError` | 把目录当文件读/写 |
| `PermissionError` | 无权限创建、写入、进入 |

所以 init 的运行时错误可以统一收口：

```python
import sys

try:
    # 建目录、写骨架……
    ...
except OSError as exc:
    print(f"chase: {exc}", file=sys.stderr)
    return 1
```

- 捕获 `OSError` 即可覆盖上面全部；不要用裸 `except Exception`。
- 不要把 traceback 漏给用户；错误走 stderr，退出 1。
- 错误前缀固定 `chase:`；契约里要求的特定文案（如 `<path> is not a directory`）自己拼，不要依赖系统本地化的 `strerror`。
- argparse 的用法错误抛的是 `SystemExit(2)`，不是 `OSError`，两套退出码不要混。

#### 9.10 删除、符号链接、临时目录

init 不删东西，但测试和排错会用：

- `p.unlink()` 删文件/符号链接；`missing_ok=True` 时不存在也不报错。
- `p.rmdir()` 只能删空目录；非空抛 `OSError`（`errno.ENOTEMPTY`）。
- 非空目录要 `shutil.rmtree(p)`。
- 符号链接：`link.is_symlink()` 为 True；断链 `exists()` 为 False。
- 测试一律用临时目录，自动清理：

```python
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    ...
```

`with` 结束自动删树；**绝不要在仓库根目录跑 `chase init`**。

#### 9.11 init 任务 ↔ pathlib 写法对照

| init 要做的事 | 写法 | 注意 |
|---|---|---|
| 用户路径转绝对 | `root = Path(args.path).resolve()` | 路径可以还不存在 |
| 目标是文件 | `root.is_file()` | 在 mkdir 之前判断 |
| 建多级目录 | `root.mkdir(parents=True, exist_ok=True)` | 重初始化也安全 |
| `.git` 存在但是文件 | `(root / ".git").is_file()` | worktree 场景报错 |
| 建空目录 | `p.mkdir(parents=True, exist_ok=True)` | objects/info、refs/heads… |
| 写 HEAD | `write_text(..., encoding="utf-8", newline="\n")` | 内容结尾必须有 `\n` |
| 写 config | 同上，内容用 `\t` | 重初始化不覆盖 |
| 保留已有文件 | `if not p.exists(): p.write_text(...)` | 只补缺失的 |
| 读回校验 | `read_text` / `read_bytes` | 测试用 |
| 列目录对照 | `sorted(p.name for p in git.iterdir())` | 顺序不稳定 |
| 测试临时目录 | `tempfile.TemporaryDirectory()` | 绝不碰仓库根 |

#### 9.12 坑清单

1. `Path("~")` 不会展开；用 `expanduser()` 或 `Path.home()`。
2. `Path("/a") / "/b"` 等于 `/b`，左边被丢掉。
3. `Path("a/../b")` 构造时**不**折叠 `..`；`resolve()` 才折叠。
4. `Path("file").parent` 是 `.`，不是空字符串。
5. `mkdir(exist_ok=True)` 不建父目录；同名是文件时仍报 `FileExistsError`。
6. `write_text()` 会清空旧内容；追加要用 `open("a")`。
7. 不写 `encoding` 就用系统默认编码；仓库文件显式 `utf-8`。
8. Windows 上不写 `newline="\n"` 会写出 `\r\n`；HEAD 逐字节检查会失败。
9. `iterdir()` / `rglob()` 顺序不保证，断言前排序。
10. 断链的 `exists()` 是 `False`；判断链接本身用 `is_symlink()`。
11. `exists()` 在权限不足时可能是 `False`；要异常就 `stat()`。
12. `Path` 和字符串不相等：`Path("a") == "a"` 是 `False`。
13. 写文件前父目录必须存在；`write_text` 不会替你 `mkdir`。
14. 测试在仓库根跑 init 会把课程仓库重初始化——只用临时目录。

#### 9.13 小练习（不要动 init 代码）

1. 先猜再跑：`Path("a") / "/b"`、`Path("a/../b")`、`Path("a/../b").resolve()` 分别是什么？跑 demo1 对答案。
2. 在 `TemporaryDirectory()` 里建出 `objects/{info,pack}`、`refs/{heads,tags}`，写一个内容恰为 `ref: refs/heads/master\n` 的 HEAD；用 `read_bytes()` 断言结尾是 `b"\n"`，再打印排序后的树。
3. 写一个 `describe(p: Path) -> str`，返回 `"file"` / `"dir"` / `"missing"` / `"other"`；用普通文件、目录、不存在的路径、断链各测一次。

延伸阅读：Python 官方文档 [pathlib](https://docs.python.org/3/library/pathlib.html)、[os](https://docs.python.org/3/library/os.html)、[shutil](https://docs.python.org/3/library/shutil.html)。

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
| 2026-12-09 22:02 | 增补第 9 节「pathlib 与文件操作零基础」；新增 `BackgroundKonwledge/pathlib/` 四个 demo 并实测通过 |
| 2026-12-10 13:01 | 状态改为暂停；路线改版审核中，见 plans/03-设计优先改版方案.md |
