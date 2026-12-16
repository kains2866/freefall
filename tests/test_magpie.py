from argparse import Namespace

import pytest

from freefall.cli import _config_from_args
from freefall.config import ConfigError
from freefall.providers import get_provider


def test_magpie_uses_configured_planner(tmp_path, monkeypatch):
    path = tmp_path / "config.toml"
    args = Namespace(config=path, provider="magpie:managed")
    url = "http://127.0.0.1:3456/agent/freefall/v1"
    path.write_text(f'provider = "openai-compatible:group/vision"\n[base_urls]\nopenai-compatible = "{url}"\n')
    monkeypatch.delenv("FREEFALL_PROVIDER", raising=False)
    monkeypatch.delenv("FREEFALL_OPENAI_COMPATIBLE_BASE_URL", raising=False)
    monkeypatch.setenv("OPENAI_COMPATIBLE_API_KEY", "unrelated")
    cfg = _config_from_args(args)
    planner = get_provider(cfg.provider, cfg)
    assert planner.model == "group/vision"
    assert planner.base_url == url
    assert "authorization" not in planner.headers()
    monkeypatch.setenv("FREEFALL_OPENAI_COMPATIBLE_BASE_URL", "https://example.org/agent/freefall/v1")
    with pytest.raises(ConfigError, match="Magpie"):
        _config_from_args(args)
    path.write_text('provider = "openai:other"\n')
    with pytest.raises(ConfigError, match="Magpie"):
        _config_from_args(args)
    args.provider = "fake:demo"
    assert _config_from_args(args).provider == "fake:demo"
