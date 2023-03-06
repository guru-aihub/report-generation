"""
Comprehensive Inspection Report Generator
Leverages OpenAI GPT to enhance inspection reports with detailed descriptions,
confidence scores, and recommendations.

This module orchestrates the report generation process using modular components:
- DataLoader: Handles data loading and validation
- LLMService: Manages OpenAI GPT interactions
- ReportFormatter: Formats the final report
"""

import os
from typing import Optional
from datetime import datetime

from data_loader import DataLoader
from llm_service import LLMService
from report_formatter import ReportFormatter

# Try to import config, but make it optional
try:
    from config import OPENAI_API_KEY as CONFIG_API_KEY, OPENAI_MODEL as CONFIG_MODEL
except ImportError:
    CONFIG_API_KEY = None
    CONFIG_MODEL = None


class InspectionReportGenerator:
    """
    Generates comprehensive inspection reports using OpenAI GPT.
    
    This class orchestrates the report generation workflow by coordinating
    data loading, LLM processing, and report formatting.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the report generator.
        
        Args:
            api_key: OpenAI API key. If None, reads from config.py, then OPENAI_API_KEY env var.
            model: OpenAI model to use. If None, reads from config.py, then defaults to gpt-4o-mini.
        """
        # Try to get API key from: argument > config > environment variable
        api_key = api_key or CONFIG_API_KEY or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable, "
                "configure in config.py, or pass api_key parameter."
            )
        
        # Try to get model from: argument > config > default
        model = model or CONFIG_MODEL or "gpt-4o-mini"
        
        # Initialize modular components
        self.data_loader = DataLoader()
        self.llm_service = LLMService(api_key=api_key, model=model)
        self.report_formatter = ReportFormatter()
    
    def generate_report(self, classification_file: str, output_file: Optional[str] = None) -> str:
        """
        Generate comprehensive inspection report from classification results.
        
        This is the main entry point for report generation. It coordinates:
        1. Loading and validating classification data
        2. Processing each defect through LLM for enhancement
        3. Generating executive summary
        4. Formatting and saving the final report
        
        Args:
            classification_file: Path to CSV file with classification results
            output_file: Path to save the report (optional, defaults to timestamped file)
            
        Returns:
            Path to generated report file
            
        Raises:
            FileNotFoundError: If classification file doesn't exist
            ValueError: If data validation fails
        """
        # Step 1: Load and validate data
        print("Loading classification results...")
        df = self.data_loader.load_classification_results(classification_file)
        
        print(f"Processing {len(df)} defect detections...")
        
        # Step 2: Process each defect through LLM
        enhanced_defects = []
        for idx, row in df.iterrows():
            print(f"Processing defect {idx + 1}/{len(df)}: {row.get('defect_type', 'Unknown')}")
            
            defect_info = self.data_loader.get_defect_info(row)
            enhanced_defect = self.llm_service.generate_defect_description(
                defect_type=defect_info['defect_type'],
                confidence=defect_info['confidence'],
                location=defect_info.get('location'),
                severity=defect_info.get('severity')
            )
            enhanced_defects.append(enhanced_defect)
        
        # Step 3: Generate executive summary
        print("Generating executive summary...")
        summary = self.llm_service.generate_summary(enhanced_defects)
        
        # Step 4: Format and save report
        report = self.report_formatter.format_report(
            defects=enhanced_defects,
            summary=summary,
            original_df_count=len(df)
        )
        
        # Determine output file path
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"inspection_report_{timestamp}.txt"
        
        # Save report to file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\nReport generated successfully: {output_file}")
        return output_file
    
    def generate_defect_description(self, defect_type: str, confidence: float,
                                   location: Optional[str] = None,
                                   severity: Optional[str] = None) -> dict:
        """
        Generate detailed description for a single defect using GPT.
        
        Convenience method for processing individual defects.
        
        Args:
            defect_type: Type of defect
            confidence: Confidence score (0-1)
            location: Location of defect (optional)
            severity: Severity level (optional)
            
        Returns:
            Dictionary with enhanced defect information
        """
        return self.llm_service.generate_defect_description(
            defect_type=defect_type,
            confidence=confidence,
            location=location,
            severity=severity
        )


def main():
    """Main function to run the report generator from command line."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generate comprehensive inspection reports using OpenAI GPT"
    )
    parser.add_argument(
        "input_file",
        help="Path to CSV file with classification results"
    )
    parser.add_argument(
        "-o", "--output",
        help="Output file path (optional)"
    )
    parser.add_argument(
        "--api-key",
        help="OpenAI API key (or set OPENAI_API_KEY env var)"
    )
    parser.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="OpenAI model to use (default: gpt-4o-mini)"
    )
    
    args = parser.parse_args()
    
    try:
        generator = InspectionReportGenerator(api_key=args.api_key, model=args.model)
        output_file = generator.generate_report(args.input_file, args.output)
        print(f"\n✓ Report saved to: {output_file}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
