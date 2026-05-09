"""Configuration tests."""
from __future__ import annotations

import json
from pathlib import Path

from src.config import Config

class TestConfig:
    def test_default_config(self):
        config = Config()
        assert config.max_workers == 4
        assert config.batch_size == 100
        assert config.strict_mode is False

    def test_config_from_json(self, tmp_path):
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps({'max_workers': 8, 'strict_mode': True}))
        
        config = Config.from_file(config_file)
        assert config.max_workers == 8
        assert config.strict_mode is True

    def test_config_to_dict(self):
        config = Config(max_workers=10)
        data = config.to_dict()
        assert data['max_workers'] == 10
        assert 'custom' in data
