# GenAR Challenge Pipeline

A structured pipeline for text generation, context building, analytics evaluation, and human-in-the-loop review using HuggingFace models.

## Project Structure

```
genar-challenge/
├── src/
│   ├── __init__.py          # Package initialization
│   ├── data_loader.py       # Input data loading & validation
│   ├── analytics.py         # Text & quality metrics analytics
│   ├── context_builder.py   # Context formatting & prompt creation
│   ├── generator_hf.py      # HuggingFace LLM generation wrapper
│   ├── human_review.py      # Human review interface & feedback logger
│   ├── main_hf.py           # Main orchestration pipeline script
│   └── utils.py             # Logging, IO, and helper utilities
├── prompts/
│   └── section_prompts.py   # Prompt templates and section management
├── tests/
│   └── test_analytics.py    # Unit tests for text analytics module
├── output/
│   └── .gitkeep             # Generated outputs directory
├── README.md                # Project documentation
├── requirements.txt         # Dependencies
├── setup.py                 # Package setup file
└── .gitignore               # Git ignore rules
```

## Quick Start

### Installation

1. Navigate to the project directory:
   ```bash
   cd genar-challenge
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or install as an editable package:
   ```bash
   pip install -e .
   ```

### Running the Pipeline

Run the HuggingFace generation pipeline with default settings:
```bash
python -m src.main_hf
```

Optionally pass custom arguments:
```bash
python -m src.main_hf --model "gpt2" --prompt-section "introduction" --review
```

### Running Tests

Execute test suite with pytest:
```bash
pytest tests/
```

## Features

- **Data Loader**: Load dataset entries from JSON, JSONL, or CSV formats.
- **Context Builder**: Assemble dynamic prompts using templates defined in `prompts/section_prompts.py`.
- **HuggingFace Generator**: HuggingFace text generation interface supporting model selection, temperature, top_p, and custom generation flags.
- **Analytics Engine**: Compute lexical diversity, readability metrics, token counts, and keyword density.
- **Human Review Module**: CLI interface for human-in-the-loop evaluation and scoring.
