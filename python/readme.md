# 更换源镜像
sudo cp -a /etc/apt/sources.list /etc/apt/sources.list.bak.$(date +%Y%m%d%H%M%S)
sudo tee /etc/apt/sources.list <<'EOF'
deb https://mirrors.aliyun.com/ubuntu/ jammy main restricted universe multiverse
deb https://mirrors.aliyun.com/ubuntu/ jammy-updates main restricted universe multiverse
deb https://mirrors.aliyun.com/ubuntu/ jammy-backports main restricted universe multiverse
deb https://mirrors.aliyun.com/ubuntu/ jammy-security main restricted universe multiverse
EOF
# 搭建python 环境
sudo apt-get update

sudo apt-get install -y --no-install-recommends \
  python3-pip python3-venv python3-dev python3-setuptools \
  build-essential gcc g++ make cmake pkg-config \
  libssl-dev zlib1g-dev libbz2-dev libreadline-dev libsqlite3-dev \
  libffi-dev liblzma-dev libncursesw5-dev tk-dev uuid-dev \
  ca-certificates curl wget git unzip zip jq ripgrep fd-find

sudo ln -sf "$(command -v fdfind)" /usr/local/bin/fd
验证
python3 --version          # Python 3.10.12
python3 -m pip --version   # pip 22.0.2
gcc --version | head -1

‌python3-pip‌：Python 3 的包管理工具，用于安装、卸载第三方库。系统预装 Python 时通常不带 pip，需单独安装。
‌python3-venv‌：虚拟环境支持模块，让每个项目有独立的依赖空间，避免版本冲突。
‌python3-dev‌：Python 3 的开发头文件和静态库，安装含 C 代码的包（如 numpy、pandas）时编译必需。
‌python3-setuptools‌：打包和分发 Python 包的工具，增强 distutils 功能，很多包安装时依赖它

# vscode 搭建环境

  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.terminal.activateEnvironment": true,
  "python.analysis.typeCheckingMode": "basic",
  "editor.formatOnSave": true,
  "editor.rulers": [100],
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": {
      "source.fixAll": "explicit",
      "source.organizeImports": "explicit"
    }
  },
  "python.testing.pytestEnabled": true,
  "python.testing.pytestArgs": ["tests"],
  "files.eol": "\n"


# Python 调试

你刚遇到的 `FileNotFoundError` 促使你开始学调试：**会用调试器，就不会再用 `print` 到处试。**

你已经装了 Microsoft 的 Python 扩展（`ms-python.python` + `debugpy`），可以直接用。

## 一、最常用的 4 步（VS Code 断点调试）

| 操作 | 快捷键 | 说明 |
|---|---|---|
| 打断点 | 在行号左侧点一下 | 出现**红点**，程序跑到这行暂停 |
| 开始调试 | `F5` | 停在第一个断点 |
| 单步跳过 | `F10` (Step Over) | 执行当前行，遇到函数**不进入函数内部** |
| 单步进入 | `F11` (Step Into) | **进入函数内部**查看 |

另外两个关键操作：
- `Shift+F5` 停止调试
- `F9` 切换断点（光标所在行）

## 二、断点停下来后看什么

左侧会弹出三个面板，**重点是第一个**：

| 面板 | 内容 |
|---|---|
| **VARIABLES（变量）** | 当前作用域所有变量及其值，**列表和字典可展开** |
| WATCH（监视） | 自己输入表达式，比如 `len(text)`、`p.parent` |
| CALL STACK（调用栈） | 谁调了谁，点任意一帧可回看当时的变量 |

**VARIABLES 面板就是你想要的“现场检查”**：函数执行到一半时，变量实际是什么值，直接看，不必猜。

## 三、立刻用它查你那个报错

打开 `day4.py`（或你现在调试的文件）：

1. 在报错那行 `text = Path(...).read_text(...)` 的**下一行**打红点
2. `F5` 启动
3. 程序停住后，在 VARIABLES 里展开 `self` 或看 `Path("test.py")` 的值
4. **在 WATCH 面板里输入**：`Path("test.py").resolve()`

```
Path("test.py").resolve()
→ WindowsPath('D:/github/acc/test.py')     ← 你看！
```

这就是它实际去找的**绝对路径**。一眼就能看出它跑到了错误目录。



## 五、不想用图形界面：在代码里断点

```python
def avg(nums):
    breakpoint()        # ← 运行到这里会进入 pdb 交互式调试
    return sum(nums) / len(nums)
```

运行时进入 pdb 后，常用命令有：

| 命令 | 作用 |
|---|---|
| `n` (next) | 下一行，不进函数 |
| `s` (step) | 进入函数 |
| `c` (continue) | 继续到下一个断点 |
| `p 变量名` | 打印变量 |
| `pp 变量名` | 格式化打印（列表/字典好看） |
| `l` | 显示当前附近 11 行代码 |
| `w` (where) | 打印调用栈 |
| `q` (quit) | 退出 |

**这比到处写 `print` 强得多**，因为只有真的执行到那里才会停下，而且能逐行观察。

## 六、调试和 print 应该怎么分工

| 场景 | 用什么 |
|---|---|
| 看一眼某个值 | `print()` 就够了 |
| 循环里出问题，想知道第几次出错 | **断点**（配合条件断点） |
| 多层函数调用，不知道哪层出错 | **断点 + CALL STACK** |
| 偶发、难复现 | **日志**（logging，比 print 强） |

### 条件断点（循环调试神器）

红点上**右键 → Edit Breakpoint → Expression**，输入：

```python
i == 3
```

这样只在 `i` 等于 3 时停下，不用手动按 97 次 F10。

## 七、调试最重要的思路

> **在“错误发生前一行”停下来，检查所有输入。**

你昨天的报错是：**某个函数收到的路径参数，并不是你以为的那个值**。调试器的价值就在这里：**所有排查工作的第一步永远都是“先把变量的实际值看清楚，再猜原因”。**

## 现在动手做：

1. 在 `d:\github\acc\python` 新建 `debug_demo.py`，内容如下：

```python
from pathlib import Path

def read_file(name):
    p = Path(name)
    print("我要找:", p.resolve())      # 对比用
    return p.read_text(encoding="utf-8")

text = read_file("test.py")
print(text)
```

2. 在 `return p.read_text(...)` 那行打红点
3. `F5` 运行，在 WATCH 里输入 `p.resolve()`
4. 看它显示了什么绝对路径，这一步就是找出根本原因

如果运行时报 `FileNotFoundError`，你也能在断点处看到 `p` 的真实值，这和让程序直接抛异常得到的**信息量完全不同**。

---

跑通后告诉我，继续 Day 5（JSON）。或者你想先把 `launch.json` 的 `cwd` 配上，我把完整配置写给你。

> text = Path("test.py") test.py路径与程序无关





WSL 里没装 pytest
代码块


/usr/bin/python3: No module named pytest
python3 -m pytest 需要先在 WSL 的 Python 里安装 pytest。你现在只在 Windows 侧的 venv 里装过。

修法（WSL 终端里执行）
bash


# 方案 A：用 venv（推荐）
sudo apt install -y python3-venv python3-pip
python3 -m venv ~/venvs/py313
source ~/venvs/py313/bin/activate
pip install pytest
python -m pip install python-dotenv
/home/pirate/venvs/acc/bin/python -m pip install pytest python-dotenv requests openai

# 方案 B：用户级安装（不动系统，够用）
pip3 install --user pytest
装完验证：

bash


python3 -m pytest --version
# pytest 8.x.x

# pip install python-dotenv

# vscode settings.json
    "code-runner.executorMap": {
        "python": "python3 -u"
    },
    "python.defaultInterpreterPath": "/home/pirate/venvs/py313/bin/python",
    "python.terminal.activateEnvironment": true,
    "code-runner.executorMap": {
        "python": "/home/pirate/venvs/acc/bin/python -u"
    }

# pytest 输出打印
-s 只是让 print 能显示；-v 和 -rA 才是让输出真正打印出来的开关


完成，并且跑通了真实请求。

## 改了什么

**1. `chapter1/context/config.py`**（第 78–81 行）：新增 `MAAS_API_KEY` 和 `MAAS_BASE_URL`。

```python
    MAAS_API_KEY: str = os.getenv("MAAS_API_KEY", "")
    MAAS_BASE_URL: str = os.getenv(
        "MAAS_BASE_URL", "https://maas.hikvision.com.cn/v1"
    )
```

**2. `chapter1/context/.env`**：新建该文件。`.env` 是 `config.py` 通过 `load_dotenv(find_dotenv())` 自动加载的文件。

```dotenv
# MAAS (Hikvision) - OpenAI-compatible gateway
MAAS_API_KEY=sk-6a5679a432e248409e2cca04f7c73bc2
MAAS_BASE_URL=https://maas.hikvision.com.cn/v1

# Make maas the default provider for this experiment
LLM_PROVIDER=maas
MODEL_NAME=DeepSeek-V4.1-flash-1017
```

**3. `agentbook/providers/registry.py`**：**这里才是关键**。

`config.py` 里的 `PROVIDERS` 和 `resolve_backend` 都是从共享包 `agentbook.providers` 导入的，不在 `config.py` 里登记。因此只改 `config.py` 时，`--provider maas` 会报：

```
ValueError: Unsupported provider: 'maas'.
```

新增的注册项如下：

```python
"maas": Provider(
    name="maas",
    base_url="https://maas.hikvision.com.cn/v1",
    default_model="DeepSeek-V4.1-flash-1017",
    key_vars=("MAAS_API_KEY",),
    base_url_var="MAAS_BASE_URL",     # 让 .env 里的 BASE_URL 生效
),
```

## 验证结果

```
maas in SUPPORTED_PROVIDERS: True
LLM_PROVIDER = maas
model        = DeepSeek-V4.1-flash-1017
backend      = provider=maas
  base_url   = https://maas.hikvision.com.cn/v1
  model      = DeepSeek-V4.1-flash-1017
  key        = sk-6a5... (35 chars)
  openrouter = False
validate()   = True
```

真实 API 调用：

```
OK  0.2s  -> '你好'
```

## 使用方法

```bash
cd /mnt/d/github/ai-agent-book/chapter1/context
/home/pirate/venvs/acc/bin/python main.py --mode single --task "你好"
```

`.env` 里已经设了 `LLM_PROVIDER=maas`，因此不用再加 `--provider`。想临时切换：

```bash
python main.py --provider kimi --task "你好"
```

## 两点提醒

**`.env` 已被 git 忽略**

```
.gitignore:5:.*	chapter1/context/.env
```

根 `.gitignore` 的 `.*` 规则覆盖了它，所以密钥不会进版本库。

**你要不要把这个改动提交上游？**

`agentbook/providers/registry.py` 是 ai-agent-book 仓库的共享文件，新增 `maas` 会让：

- `d:\github\acc\python\agentbook\providers\registry.py`（你的副本）与上游产生差异
- `chapter1/context/tests/` 里若有用例断言 `SUPPORTED_PROVIDERS` 的完整列表，可能会失败

要我把 `d:\github\acc\python\agentbook\providers\registry.py` 也同步加一条 `maas` 吗？你之前已经在那里加过，但没有 `base_url_var`，现在正好一并补齐。

#二、创建目录与虚拟环境
mkdir -p ~/learn-python/src/learnpy ~/learn-python/tests
cd ~/learn-python
uv venv --seed --python 3.12 .venv
source .venv/bin/activate
uv pip install -e . pytest pytest-cov ruff      # -e 需要先有 pyproject.toml，见下一步

# 正确配置 pip 源（一次性修好） 
mkdir -p ~/.config/pip
cat > ~/.config/pip/pip.conf <<'EOF'
[global]
index-url = https://mirrors.aliyun.com/pypi/simple/
extra-index-url = https://pypi.tuna.tsinghua.edu.cn/simple
trusted-host = mirrors.aliyun.com
               pypi.tuna.tsinghua.edu.cn
timeout = 60
EOF