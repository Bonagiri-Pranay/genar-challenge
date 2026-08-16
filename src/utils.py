import pandas as pd
from typing import Dict, Any
import json
from datetime import datetime

def format_percentage(value: int, total: int) -> str:
    """Format a value as a percentage."""
    if total == 0:
        return "0.0%"
    return f"{(value / total * 100):.1f}%"

def safe_divide(numerator: int, denominator: int, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero."""
    if denominator == 0:
        return default
    return numerator / denominator

def format_table(data: Dict[Any, Any], headers: list = None) -> str:
    """Format a dictionary as a markdown table."""
    if not data:
        return "No data available."
    
    if headers is None:
        headers = ["Key", "Value"]
    
    rows = []
    for key, value in data.items():
        rows.append(f"| {key} | {value} |")
    
    header_line = f"| {headers[0]} | {headers[1]} |"
    separator = "| --- | --- |"
    
    return "\n".join([header_line, separator] + rows)

def save_json(data: Dict[str, Any], file_path: str) -> None:
    """Save data as JSON file."""
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2, default=str)

def load_json(file_path: str) -> Dict[str, Any]:
    """Load data from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)

def get_timestamp() -> str:
    """Get current timestamp as string."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")