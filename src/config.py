"""Configuration management with file support."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

@dataclass
class Config:
    """Application configuration."""
    
    # Processing settings
    max_workers: int = 4
    batch_size: int = 100
    timeout_seconds: int = 30
    
    # Output settings
    pretty_print: bool = True
    include_metadata: bool = True
    
    # Validation
    strict_mode: bool = False
    max_items: Optional[int] = None
    
    # Custom settings
    custom: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_file(cls, path: Path) -> Config:
        """Load configuration from YAML or JSON file."""
        content = path.read_text()
        
        if path.suffix in ('.yaml', '.yml'):
            data = yaml.safe_load(content)
        else:
            data = json.loads(content)
        
        return cls(**data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'max_workers': self.max_workers,
            'batch_size': self.batch_size,
            'timeout_seconds': self.timeout_seconds,
            'pretty_print': self.pretty_print,
            'include_metadata': self.include_metadata,
            'strict_mode': self.strict_mode,
            'max_items': self.max_items,
            'custom': self.custom,
        }
