# Inspection Report Generator

Takes AI classification results and turns them into detailed inspection reports using OpenAI GPT. Adds descriptions, recommendations, and impact analysis to your defect data.

## What It Does

You feed it a CSV with defect classifications (type, confidence score, location), and it generates a full report with:
- Detailed descriptions for each defect
- Confidence level assessments
- Actionable recommendations
- Impact analysis
- Executive summary

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your OpenAI API key:
   ```bash
   # Windows PowerShell
   $env:OPENAI_API_KEY="your-api-key-here"
   
   # Linux/Mac
   export OPENAI_API_KEY="your-api-key-here"
   ```

3. Run it:
   ```bash
   python report_generator.py sample_data.csv
   ```

## Input Format

Your CSV needs at least these columns:
- `defect_type` - Type of defect (e.g., "crack", "corrosion")
- `confidence` - Score from 0.0 to 1.0

Optional columns:
- `location` - Where it was found
- `severity` - high/medium/low
- `image_id` - Image identifier

Example:
```csv
defect_type,confidence,location,severity
crack,0.92,Section A-12,high
corrosion,0.85,Section B-05,high
```

## Usage

Basic:
```bash
python report_generator.py sample_data.csv
```

Custom output file:
```bash
python report_generator.py sample_data.csv -o my_report.txt
```

Different model:
```bash
python report_generator.py sample_data.csv --model gpt-4o
```

## Project Structure

```
report-generation/
├── report_generator.py      # Main entry point
├── data_loader.py          # CSV loading and validation
├── llm_service.py          # OpenAI API calls
├── report_formatter.py     # Report formatting
├── config.py               # Configuration
├── sample_data.csv         # Example data
└── requirements.txt        # Dependencies
```

## Using in Code

```python
from report_generator import InspectionReportGenerator

generator = InspectionReportGenerator()
output_file = generator.generate_report("results.csv", "report.txt")
```

Or use modules separately:
```python
from data_loader import DataLoader
from llm_service import LLMService

loader = DataLoader()
df = loader.load_classification_results("results.csv")

llm = LLMService(api_key="your-key")
defect_info = llm.generate_defect_description("crack", 0.92, "Section A-12", "high")
```

## Configuration

Default model is `gpt-4o-mini` (cheapest option). Change it:
- Command line: `--model gpt-4o`
- Environment: Set `OPENAI_MODEL` in config.py
- Code: Pass `model` parameter to `InspectionReportGenerator()`

## Troubleshooting

**API key error**: Set `OPENAI_API_KEY` environment variable or use `--api-key` flag

**Missing columns**: Make sure your CSV has `defect_type` and `confidence` columns

**Rate limits**: The script processes defects one at a time. If you hit limits, wait a bit or use a slower model.

## Notes

- Reports are saved as text files with timestamps
- API calls can fail - the script has fallbacks
- Review generated reports before using (GPT can make mistakes)
- Don't commit API keys to git
