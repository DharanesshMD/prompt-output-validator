"""Core processing logic with async support."""
from __future__ import annotations

import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List

from src.config import Config
from src.core.exceptions import ProcessingError, ValidationError
from src.utils.validators import validate_item

logger = logging.getLogger(__name__)

class Processor:
    """Main processor with batch and concurrent execution support."""
    
    def __init__(self, config: Config):
        self.config = config
        self.stats = {'processed': 0, 'errors': 0, 'skipped': 0}
    
    def process_file(self, input_path: Path) -> Dict[str, Any]:
        """Process input file and return results."""
        logger.info(f"Processing file: {input_path}")
        
        # Load input
        try:
            data = json.loads(input_path.read_text())
        except json.JSONDecodeError as e:
            raise ProcessingError(f"Invalid JSON: {e}")
        
        items = data if isinstance(data, list) else [data]
        
        # Limit items if configured
        if self.config.max_items:
            items = items[:self.config.max_items]
        
        # Process items
        results = self._process_batch(items)
        
        output = {
            'items': results,
            'stats': {
                'total': len(items),
                'processed': self.stats['processed'],
                'errors': self.stats['errors'],
                'skipped': self.stats['skipped'],
            }
        }
        
        if self.config.include_metadata:
            output['metadata'] = {
                'config': self.config.to_dict(),
                'input_file': str(input_path),
            }
        
        return output
    
    def _process_batch(self, items: List[Dict]) -> List[Dict]:
        """Process items with thread pool."""
        results = []
        
        with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
            futures = {
                executor.submit(self._process_single, item): idx
                for idx, item in enumerate(items)
            }
            
            for future in as_completed(futures):
                try:
                    result = future.result()
                    if result:
                        results.append(result)
                except Exception as e:
                    logger.error(f"Processing error: {e}")
                    self.stats['errors'] += 1
        
        return results
    
    def _process_single(self, item: Dict) -> Dict[str, Any]:
        """Process single item."""
        try:
            # Validate
            if self.config.strict_mode:
                validate_item(item)
            
            # Transform
            result = self._transform(item)
            self.stats['processed'] += 1
            return result
            
        except ValidationError as e:
            logger.warning(f"Validation failed: {e}")
            self.stats['skipped'] += 1
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            self.stats['errors'] += 1
            return None
    
    def _transform(self, item: Dict) -> Dict[str, Any]:
        """Transform item to output format."""
        return {
            'id': item.get('id', 'generated'),
            'processed': True,
            'priority': item.get('priority', 5),
            'data': item,
        }
