"""
Data Loader Module
Handles loading and validation of classification results from CSV files.
"""

import pandas as pd
from typing import Optional


class DataLoader:
    """Handles loading and validation of classification data."""
    
    REQUIRED_COLUMNS = ['defect_type', 'confidence']
    OPTIONAL_COLUMNS = ['location', 'severity', 'image_id']
    
    @staticmethod
    def load_classification_results(file_path: str) -> pd.DataFrame:
        """
        Load classification results from CSV file.
        
        Expected columns:
        - defect_type: Type of defect detected (required)
        - confidence: Confidence score 0-1 (required)
        - location: Location of the defect (optional)
        - severity: Severity level (optional)
        - image_id: Identifier for the inspection image (optional)
        
        Args:
            file_path: Path to CSV file with classification results
            
        Returns:
            DataFrame with classification results
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If required columns are missing or data is invalid
        """
        try:
            df = pd.read_csv(file_path)
        except FileNotFoundError:
            raise FileNotFoundError(f"Classification file not found: {file_path}")
        except Exception as e:
            raise ValueError(f"Error reading CSV file: {str(e)}")
        
        # Validate required columns
        missing_columns = [col for col in DataLoader.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}. "
                f"Required columns: {DataLoader.REQUIRED_COLUMNS}"
            )
        
        # Validate confidence scores
        DataLoader._validate_confidence_scores(df)
        
        # Validate data types
        DataLoader._validate_data_types(df)
        
        return df
    
    @staticmethod
    def _validate_confidence_scores(df: pd.DataFrame) -> None:
        """Validate that confidence scores are in valid range (0-1)."""
        if not df['confidence'].dtype in ['float64', 'float32', 'int64', 'int32']:
            raise ValueError("Confidence column must be numeric")
        
        invalid_scores = df[(df['confidence'] < 0) | (df['confidence'] > 1)]
        if not invalid_scores.empty:
            raise ValueError(
                f"Invalid confidence scores found. Confidence must be between 0 and 1. "
                f"Found {len(invalid_scores)} invalid rows."
            )
    
    @staticmethod
    def _validate_data_types(df: pd.DataFrame) -> None:
        """Validate that defect_type is a string."""
        if 'defect_type' in df.columns:
            if not df['defect_type'].dtype == 'object':
                raise ValueError("defect_type column must contain text/string values")
    
    @staticmethod
    def get_defect_info(row: pd.Series) -> dict:
        """
        Extract defect information from a DataFrame row.
        
        Args:
            row: Pandas Series representing a single row
            
        Returns:
            Dictionary with defect information
        """
        return {
            'defect_type': row['defect_type'],
            'confidence': float(row['confidence']),
            'location': row.get('location'),
            'severity': row.get('severity'),
            'image_id': row.get('image_id')
        }
    
    @staticmethod
    def validate_file_path(file_path: str) -> bool:
        """
        Check if file path is valid (exists and is a CSV file).
        
        Args:
            file_path: Path to check
            
        Returns:
            True if valid, False otherwise
        """
        import os
        if not os.path.exists(file_path):
            return False
        if not file_path.lower().endswith('.csv'):
            return False
        return True






