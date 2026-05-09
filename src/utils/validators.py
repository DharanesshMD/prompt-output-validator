"""Input validation utilities."""
from __future__ import annotations

from typing import Any, Dict

from src.core.exceptions import ValidationError

def validate_item(item: Dict[str, Any]) -> None:
    """Validate item structure."""
    if not isinstance(item, dict):
        raise ValidationError("Item must be a dictionary")
    
    # Check required fields
    required = ['id']
    for field in required:
        if field not in item:
            raise ValidationError(f"Missing required field: {field}")
    
    # Validate priority if present
    if 'priority' in item:
        p = item['priority']
        if not isinstance(p, (int, float)) or not (1 <= p <= 10):
            raise ValidationError("Priority must be between 1 and 10")
