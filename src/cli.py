"""Command-line interface."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

from src.config import Config
from src.core.processor import Processor
from src.utils.logging import setup_logging

console = Console()

def print_version(ctx, param, value):
    if not value or ctx.resilient_parsing:
        return
    console.print("prompt-output-validator v1.0.0")
    ctx.exit()

def print_banner():
    console.print("[bold blue]prompt-output-validator[/bold blue]")
    console.print("[dim]Automated quality evaluation system for LLM outputs with multi-dimensional scoring.[/dim]")
    console.print()

def validate_input_file(ctx, param, value):
    if value is None:
        return value
    path = Path(value)
    if not path.exists():
        raise click.BadParameter(f"Input file not found: {value}")
    return path

def validate_output_dir(ctx, param, value):
    if value is None:
        return value
    path = Path(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

@click.group()
@click.option(
    "--version",
    is_flag=True,
    callback=print_version,
    expose_value=False,
    is_eager=True,
    help="Show version and exit"
)
def cli():
    """prompt-output-validator CLI"""
    pass

@cli.command()
@click.option(
    "-i", "--input",
    required=True,
    callback=validate_input_file,
    type=click.Path(exists=True),
    help="Input file path"
)
@click.option(
    "-o", "--output",
    required=True,
    callback=validate_output_dir,
    type=click.Path(),
    help="Output file path"
)
@click.option(
    "-c", "--config",
    type=click.Path(exists=True),
    help="Configuration file (YAML or JSON)"
)
@click.option(
    "-v", "--verbose",
    is_flag=True,
    help="Enable verbose logging"
)
def process(input: Path, output: Path, config: Optional[Path], verbose: bool):
    """Process input file and generate output."""
    print_banner()
    
    setup_logging(verbose=verbose)
    
    # Load configuration
    cfg = Config.from_file(config) if config else Config()
    
    # Initialize processor
    processor = Processor(cfg)
    
    try:
        with console.status("[bold green]Processing..."):
            result = processor.process_file(input)
        
        # Write output
        output.write_text(json.dumps(result, indent=2))
        
        console.print(f"[green]✓[/green] Processed {input} -> {output}")
        console.print(f"[dim]Items processed: {len(result.get('items', []))}")
        
    except Exception as e:
        console.print(f"[red]✗ Error: {e}", err=True)
        sys.exit(1)

@cli.command()
def status():
    """Show system status."""
    print_banner()
    
    table = Table(title="System Status")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details", style="dim")
    
    table.add_row("Processor", "Ready", "v1.0.0")
    table.add_row("Config", "Default", "Using built-in defaults")
    table.add_row("Logger", "Active", "Console output")
    
    console.print(table)

def main():
    """CLI entry point."""
    cli()
