"""Processor unit tests."""
from __future__ import annotations

import json
from pathlib import Path

from src.config import Config
from src.core.processor import Processor
from src.core.exceptions import ProcessingError

class TestProcessor:
    def test_process_single_valid_item(self):
        config = Config()
        processor = Processor(config)
        result = processor._process_single({'id': '1', 'priority': 8})
        assert result is not None
        assert result['processed'] is True

    def test_transform_preserves_data(self):
        config = Config()
        processor = Processor(config)
        input_data = {'id': 'test', 'custom': 'value'}
        result = processor._transform(input_data)
        assert result['data'] == input_data

    def test_process_invalid_json(self, tmp_path):
        config = Config()
        processor = Processor(config)
        
        invalid_file = tmp_path / "invalid.json"
        invalid_file.write_text("not valid json")
        
        try:
            processor.process_file(invalid_file)
            assert False, "Should have raised ProcessingError"
        except ProcessingError:
            pass  # Expected

    def test_max_items_limit(self):
        config = Config(max_items=2)
        processor = Processor(config)
        
        items = [{'id': str(i)} for i in range(10)]
        results = processor._process_batch(items)
        
        assert len(results) <= 2
