# colorprinting/demo_wrappers.py
# 同一个效果，四种写法。都没有手写 \033[...m。
# 运行: python3 demo_wrappers.py

TEXT = "hello, Yellow"

# ---------------------------------------------------------------
# 1) colorama —— 最经典的“ANSI 包装器”
#    pip install colorama
#    好处: 自动处理 Windows；名字就是颜色/样式，还是字符串拼接。
# ---------------------------------------------------------------
try:
    from colorama import Fore, Style, init

    init()  # Windows 上必需；Linux/macOS 上无害
    print("1) colorama         -> " + Fore.YELLOW + Style.BRIGHT + TEXT + Style.RESET_ALL)
except ImportError:
    print("1) colorama         -> 未安装 (pip install colorama)")

# ---------------------------------------------------------------
# 2) click.style —— 函数式，返回普通字符串
#    click 已经随环境装好了 (8.1.8)，不用新增依赖。
#    好处: 可以写单元测试（返回 str），不会直接打印。
# ---------------------------------------------------------------
import click

styled = click.style(TEXT, fg="yellow", bold=True)
print("2) click.style      -> " + styled)

# ---------------------------------------------------------------
# 3) rich —— 标记语法，可读性最好
#    rich 也已经装好了 (13.9.4)。
#    好处: [bold yellow]...[/] 读起来就是纯文本；
#          以后做 git log 的表格/面板，rich 是现成的。
#    注意: rich 通过 Console 打印，不是返回字符串。
# ---------------------------------------------------------------
from rich.console import Console

console = Console()
console.print("3) rich             -> [bold yellow]" + TEXT + "[/]")

# ---------------------------------------------------------------
# 4) colorful —— 嵌套最舒服的写法
#    pip install colorful
#    c.yellow(...) 像函数调用，还能 c.yellow(c.bold("x")) 叠样式。
# ---------------------------------------------------------------
try:
    import colorful as cf

    print("4) colorful         -> " + str(cf.bold_yellow(TEXT)))
except ImportError:
    print("4) colorful         -> 未安装 (pip install colorful)")

# ---------------------------------------------------------------
# 底线: 四个包最后都吐出同一串 ANSI 转义码。
# 封装包只负责三件事:
#   a. 可读的名字/语法，而不是数 33 是黄还是绿;
#   b. 自动 append 重置码，防止颜色“泄漏”到后面所有输出;
#   c. 在非终端（管道/重定向到文件）时自动关掉颜色。
# ---------------------------------------------------------------
