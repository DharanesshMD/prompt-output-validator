"""Structured logging configuration."""
from __future__ import annotations

import logging
import sys
from typing import Optional

from rich.logging import RichHandler

def setup_logging(
    level: Optional[int] = None,
    verbose: bool = False
) -> logging.Logger:
    """Configure structured logging."""
    log_level = level or (logging.DEBUG if verbose else logging.INFO)
    
    logging.basicConfig(
        level=log_level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[
            RichHandler(rich_tracebacks=True, markup=True)
        ]
    )
    
    return logging.getLogger(__name__)
