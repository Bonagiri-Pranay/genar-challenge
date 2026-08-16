#!/usr/bin/env python3
"""
PADER Report Generator - Main Pipeline with Hugging Face
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
import json
import torch


sys.path.insert(0, str(Path(__file__).parent))

from data_loader import DataLoader
from analytics import AnalyticsEngine
from context_builder import ContextBuilder
from generator_hf import HuggingFaceGenerator, LightweightGenerator
from human_review import HumanReview


def generate_report(
    dataset_path: str, 
    model_name: str = "microsoft/Phi-3-mini-4k-instruct",
    lightweight: bool = False,
    review: bool = True, 
    output_format: str = 'markdown',
    quantize: bool = True
):
    """Main pipeline orchestration using Hugging Face models."""
    
    print("\n" + "="*80)
    print("PADER REPORT GENERATOR - HUGGING FACE")
    print("="*80)
    print(f"Dataset: {dataset_path}")
    print(f"Model: {model_name}")
    print(f"Lightweight mode: {lightweight}")
    print(f"Review mode: {review}")
    print(f"Output format: {output_format}")
    print(f"Quantization: {quantize}")
    print("="*80 + "\n")
    
    print("[1/6] Loading data...")
    loader = DataLoader(dataset_path)
    df = loader.load()
    print(f"  - Total rows: {len(df)}")
    print(f"  - Unique cases: {len(loader.get_unique_cases())}")
    
    print("\n[2/6] Computing analytics (deterministic)...")
    analytics_engine = AnalyticsEngine(loader)
    analytics = analytics_engine.get_all_analytics()
    print(f"  - Total cases: {analytics['total_cases']}")
    print(f"  - Serious cases: {analytics['serious_split']['serious']}")
    print(f"  - Non-serious cases: {analytics['serious_split']['non_serious']}")
    
    print("\n[3/6] Building context packets for LLM...")
    context_builder = ContextBuilder(analytics)
    
    contexts = [
        context_builder.build_reporting_period_context(),
        context_builder.build_narrative_context(),
        context_builder.build_cases_summary_context(),
        context_builder.build_reaction_context(),
        context_builder.build_serious_context(),
        context_builder.build_trends_context(),
        context_builder.build_actions_context(),
        context_builder.build_index_context()
    ]
    
    contexts_by_name = {c['section']: c for c in contexts}
    
    print("\n[4/6] Generating sections with Hugging Face model...")
    
    if lightweight:
        generator = LightweightGenerator(quantize=quantize)
    else:
        generator = HuggingFaceGenerator(
            model_name=model_name,
            quantize=quantize
        )
    
    sections = generator.generate_all_sections(contexts)
    
    if review:
        print("\n[5/6] Human review step...")
        reviewer = HumanReview()
        final_sections = reviewer.review_all(sections, contexts_by_name)
    else:
        print("\n[5/6] Skipping review (--no-review flag)")
        final_sections = sections
    
    print("\n[6/6] Assembling final report...")
    report = assemble_report(final_sections, analytics, output_format)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path("output")
    output_path.mkdir(exist_ok=True)
    
    if output_format == 'markdown':
        filename = output_path / f"report_{timestamp}.md"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\nReport saved to: {filename}")
    elif output_format == 'html':
        filename = output_path / f"report_{timestamp}.html"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\nReport saved to: {filename}")

    
    print("\n" + "="*80)
    print("REPORT GENERATION COMPLETE")
    print("="*80)
    
    return report


def assemble_report(sections, analytics, output_format='markdown'):
    """Assemble sections into final report."""
    
    if output_format == 'markdown':
        return assemble_markdown(sections, analytics)
    elif output_format == 'html':
        return assemble_html(sections, analytics)
    else:
        return assemble_markdown(sections, analytics)


def assemble_markdown(sections, analytics):
    """Assemble report in Markdown format."""
    
    header = f"""# Periodic Adverse Drug Experience Report (PADER)

**Product:** Bisoprolol
**Application Number:** B-1
**Reporting Period:** {analytics.get('reporting_period', {}).get('start', 'Unknown')} to {analytics.get('reporting_period', {}).get('end', 'Unknown')}
**Report Type:** PADER
**Date of Report:** {datetime.now().strftime('%Y-%m-%d')}

---
"""
    
    body = []
    
    section_order = [
        'Reporting Period',
        'Narrative Summary and Analysis',
        'Summary Analysis of Cases',
        'Reaction/Adverse Event Analysis',
        'Serious Cases / 15-Day Alerts',
        'Trends and Important Observations',
        'History of Actions',
        'Case Index/Listing'
    ]
    
    for section_name in section_order:
        if section_name in sections:
            content = sections[section_name]
            if not content.startswith('##'):
                body.append(f"\n## {section_name}\n")
            body.append(content)
    
    footer = f"""
---
*Report generated by GenAR AI Engineering Challenge - Hugging Face*
*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Data source: Bisoprolol ICSR sample dataset*
"""
    
    return header + "\n".join(body) + footer


def assemble_html(sections, analytics):
    """Assemble report in HTML format."""
    markdown = assemble_markdown(sections, analytics)
    return f"<html><body><pre>{markdown}</pre></body></html>"


def main():
    parser = argparse.ArgumentParser(
        description='Generate PADER report using Hugging Face models'
    )
    parser.add_argument('--dataset', required=True, help='Path to CSV dataset')
    parser.add_argument('--model', default='microsoft/Phi-3-mini-4k-instruct',
                       help='Hugging Face model name')
    parser.add_argument('--lightweight', action='store_true',
                       help='Use lightweight model (Phi-3-mini)')
    parser.add_argument('--no-quantize', action='store_true',
                       help='Disable 8-bit quantization')
    parser.add_argument('--no-review', action='store_true',
                       help='Skip human review')
    parser.add_argument('--format', choices=['markdown', 'html'], 
                       default='markdown', help='Output format')
    parser.add_argument('--output', help='Output file path (optional)')
    
    args = parser.parse_args()
    
    if not Path(args.dataset).exists():
        print(f"Error: Dataset not found: {args.dataset}")
        sys.exit(1)
    
    if args.lightweight:
        model_name = "microsoft/Phi-3-mini-4k-instruct"
    else:
        model_name = args.model
    
    generate_report(
        dataset_path=args.dataset,
        model_name=model_name,
        lightweight=args.lightweight,
        review=not args.no_review,
        output_format=args.format,
        quantize=not args.no_quantize
    )


if __name__ == "__main__":
    main()