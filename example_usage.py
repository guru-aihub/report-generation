"""
Example usage script for the Inspection Report Generator.
Demonstrates how to use the generator programmatically.
"""

from report_generator import InspectionReportGenerator

def main():
    """Example of using the report generator."""
    
    # Initialize the generator
    # API key will be read from environment variable or config.py
    try:
        generator = InspectionReportGenerator()
        print("✓ Report generator initialized successfully")
    except ValueError as e:
        print(f"✗ Error: {e}")
        print("\nPlease set your OpenAI API key:")
        print("  - Set OPENAI_API_KEY environment variable, or")
        print("  - Configure in config.py, or")
        print("  - Pass api_key parameter to InspectionReportGenerator()")
        return
    
    # Generate report from sample data
    input_file = "sample_data.csv"
    output_file = "example_report.txt"
    
    print(f"\nGenerating report from {input_file}...")
    try:
        result_file = generator.generate_report(
            classification_file=input_file,
            output_file=output_file
        )
        print(f"\n✓ Report generated successfully: {result_file}")
        print("\nYou can now open and review the generated report!")
        
    except FileNotFoundError:
        print(f"✗ Error: Could not find {input_file}")
        print("Make sure sample_data.csv exists in the current directory.")
    except Exception as e:
        print(f"✗ Error generating report: {e}")

if __name__ == "__main__":
    main()
