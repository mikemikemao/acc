"""resolve_backend 的行为测试。

覆盖 resolution.py 文档字符串里写的那条优先级链：
  1. gpt-5* + 有 OpenRouter key  -> 改道 OpenRouter
  2. 自己有 key（或不需要 key）  -> 直连
  3. 否则有 OPENROUTER_API_KEY   -> 改道 OpenRouter
  4. 都没有                      -> ValueError

运行：在 d:\\github\\acc\\python 目录下 `pytest test_resolution.py -v`
"""

from __future__ import annotations
import os

import pytest

from dotenv import find_dotenv, load_dotenv

from agentbook.providers import PROVIDERS, resolve_backend
from agentbook.providers.models import Backend
from agentbook.providers.openrouter import (
    OPENROUTER_BASE_URL,
    OPENROUTER_DEFAULT_MODEL,
    map_model_to_openrouter,
)

PLACEHOLDER = "not-needed"


load_dotenv(find_dotenv())

# --------------------------------------------------------------------------
# 夹具：把环境变量清成“干净机器”的状态，避免你本机 .env 里的真 key 干扰断言
# --------------------------------------------------------------------------
@pytest.fixture
def clean_env(monkeypatch):
    for spec in PROVIDERS.values():
        for var in spec.key_vars:
            monkeypatch.delenv(var, raising=False)
        if spec.base_url_var:
            monkeypatch.delenv(spec.base_url_var, raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.delenv("OPENROUTER_BASE_URL", raising=False)
    return monkeypatch


# --------------------------------------------------------------------------
# 第 2 步：provider 自己有 key -> 直连
# --------------------------------------------------------------------------
def test_ollama_needs_no_key(clean_env):
    b = resolve_backend("ollama")
    assert b.provider == "ollama"
    assert b.base_url == "http://localhost:11434/v1"
    assert b.model == "qwen3:8b"
    assert b.api_key == PLACEHOLDER      # 空 key 会被 OpenAI 客户端拒绝，故给占位符
    assert b.using_openrouter is False

def test_maas_direct():
    key = os.getenv("MAAS_API_KEY")
    print("2. .env 里的值加载前:", os.getenv("MAAS_API_KEY"))
    if not key:
        pytest.skip("环境里没有 MAAS_API_KEY，跳过真实凭证测试")
    b = resolve_backend("maas")
    assert b.provider == "maas"
    assert b.base_url == os.getenv("MAAS_BASE_URL") or "https://maas.hikvision.com.cn/v1"
    assert b.api_key == key
    assert b.using_openrouter is False


def test_kimi_direct(clean_env):
    clean_env.setenv("MOONSHOT_API_KEY", "sk-moon")
    b = resolve_backend("kimi")
    assert b.base_url == "https://api.moonshot.cn/v1"
    assert b.api_key == "sk-moon"
    assert b.model == "kimi-k3"
    assert b.using_openrouter is False


def test_kimi_legacy_key_var(clean_env):
    """KIMI_API_KEY 是兼容用的旧变量名，排在 MOONSHOT_API_KEY 之后。"""
    clean_env.setenv("KIMI_API_KEY", "sk-old")
    assert resolve_backend("kimi").api_key == "sk-old"


def test_explicit_api_key_beats_env(clean_env):
    clean_env.setenv("MOONSHOT_API_KEY", "from-env")
    b = resolve_backend("kimi", api_key="from-arg")
    assert b.api_key == "from-arg"


def test_blank_api_key_falls_back_to_env(clean_env):
    clean_env.setenv("MOONSHOT_API_KEY", "from-env")
    b = resolve_backend("kimi", api_key="   ")
    assert b.api_key == "from-env"


def test_base_url_override(clean_env):
    clean_env.setenv("MOONSHOT_API_KEY", "sk")
    clean_env.setenv("KIMI_BASE_URL", "https://proxy.local/v1")
    assert resolve_backend("kimi").base_url == "https://proxy.local/v1"


# --------------------------------------------------------------------------
# 别名
# --------------------------------------------------------------------------
def test_alias_resolves_to_canonical(clean_env):
    clean_env.setenv("MOONSHOT_API_KEY", "sk")
    assert resolve_backend("moonshot").provider == "kimi"
    assert resolve_backend("  Kimi  ").provider == "kimi"


def test_unknown_provider_raises(clean_env):
    with pytest.raises(ValueError, match="Unsupported provider"):
        resolve_backend("no-such-vendor")


# --------------------------------------------------------------------------
# 第 3 步：没自己的 key，但有 OPENROUTER_API_KEY -> 改道
# --------------------------------------------------------------------------
def test_falls_back_to_openrouter(clean_env):
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("kimi")
    assert b.using_openrouter is True
    assert b.base_url == OPENROUTER_BASE_URL
    assert b.api_key == "sk-or-xxx"
    assert b.provider == "kimi"            # 仍然记录“用户原本要的”provider
    # 裸 id 必须映射成 OpenRouter 的带命名空间形式
    assert b.model == "moonshotai/kimi-k2.6"


def test_fallback_keeps_unknown_model_id_as_is(clean_env):
    """用户明确点了模型名，就不能偷偷换成别的厂商的模型。"""
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("kimi", model="doubao-seed-1-6")
    assert b.using_openrouter is True
    assert b.model == "doubao-seed-1-6"    # 原样透传，让 OpenRouter 自己报错


def test_fallback_without_model_uses_default(clean_env):
    """没指定模型时，空模型串才允许替换成默认模型。"""
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("kimi", model="")
    assert b.model == map_model_to_openrouter("kimi-k3")


# --------------------------------------------------------------------------
# 第 4 步：什么都没有 -> 报错，且错误信息要点名该设哪个变量
# --------------------------------------------------------------------------
def test_missing_key_error_names_vars(clean_env):
    with pytest.raises(ValueError) as ei:
        resolve_backend("kimi")
    msg = str(ei.value)
    assert "MOONSHOT_API_KEY" in msg
    assert "OPENROUTER_API_KEY" in msg
    assert "ollama" in msg                 # 提示零成本方案


# --------------------------------------------------------------------------
# 第 1 步：gpt-5* 的特殊改道规则
# --------------------------------------------------------------------------
def test_gpt5_rerouted_when_provider_is_a_default(clean_env):
    """chosen_by_reader=False 表示 provider 是代码里的默认值，不是用户选的。"""
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("krill", chosen_by_reader=False)
    assert b.model.startswith("gpt-5") or b.model.startswith("openai/")
    assert b.using_openrouter is True


def test_gpt5_honoured_when_reader_chose_gateway(clean_env):
    """用户自己点名支持的网关，就不能替他改道。"""
    clean_env.setenv("CHEAPERINFERENCE_API_KEY", "sk-ci")
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("cheaperinference", model="gpt-5.4-mini")
    assert b.provider == "cheaperinference"
    assert b.using_openrouter is False
    assert b.base_url == "https://api.cheaperinference.com/v1"


def test_gpt5_not_rerouted_without_openrouter_key(clean_env):
    clean_env.setenv("OPENAI_API_KEY", "sk-openai")
    b = resolve_backend("openai", model="gpt-5.6-luna", chosen_by_reader=False)
    assert b.using_openrouter is False
    assert b.base_url == "https://api.openai.com/v1"


def test_non_gpt5_never_rerouted_by_step1(clean_env):
    clean_env.setenv("OPENAI_API_KEY", "sk-openai")
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("openai", model="gpt-4o", chosen_by_reader=False)
    assert b.using_openrouter is False
    assert b.model == "gpt-4o"


# --------------------------------------------------------------------------
# openrouter 作为 provider 本身
# --------------------------------------------------------------------------
def test_openrouter_provider_honours_env_model(clean_env):
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    clean_env.setenv("OPENROUTER_MODEL", "qwen/qwen3-8b:free")
    b = resolve_backend("openrouter")
    assert b.model == "qwen/qwen3-8b:free"   # 文档里写的零成本配方
    assert b.using_openrouter is True


def test_openrouter_provider_default_model(clean_env):
    clean_env.setenv("OPENROUTER_API_KEY", "sk-or-xxx")
    b = resolve_backend("openrouter")
    assert b.model == OPENROUTER_DEFAULT_MODEL


def test_provider_keys_never_leak_to_openrouter(clean_env):
    """kimi 的 key 只能给 kimi 用，不能拿去当 OpenRouter 的凭证。"""
    clean_env.setenv("MOONSHOT_API_KEY", "sk-moon")
    b = resolve_backend("kimi")
    assert b.using_openrouter is False
    assert b.api_key == "sk-moon"


# --------------------------------------------------------------------------
# 聚合商：需要带命名空间的 id
# --------------------------------------------------------------------------
def test_namespaced_provider_maps_bare_model(clean_env):
    clean_env.setenv("ATLASCLOUD_API_KEY", "sk-atlas")
    b = resolve_backend("atlascloud", model="gpt-4o")
    assert b.using_openrouter is False          # 直连，不经过 OpenRouter
    assert b.base_url == "https://api.atlascloud.ai/v1"
    assert b.model == "openai/gpt-4o"           # 但 id 被映射成带命名空间的形式


def test_non_namespaced_provider_keeps_bare_model(clean_env):
    clean_env.setenv("OPPER_API_KEY", "sk-opper")
    b = resolve_backend("opper", model="claude-sonnet-4-6")
    assert b.model == "claude-sonnet-4-6"


# --------------------------------------------------------------------------
# 返回类型
# --------------------------------------------------------------------------
def test_backend_iterable_as_legacy_tuple(clean_env):
    """老代码按 4 元组解包，Backend.__iter__ 保证还能这么用。"""
    clean_env.setenv("MOONSHOT_API_KEY", "sk")
    api_key, base_url, model, using_openrouter = resolve_backend("kimi")
    assert api_key == "sk"
    assert base_url == "https://api.moonshot.cn/v1"
    assert model == "kimi-k3"
    assert using_openrouter is False


def test_backend_is_frozen(clean_env):
    b = resolve_backend("ollama")
    with pytest.raises(Exception):
        b.model = "other"      # frozen dataclass


def test_returns_backend_instance(clean_env):
    assert isinstance(resolve_backend("ollama"), Backend)
