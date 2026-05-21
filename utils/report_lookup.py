"""
Utility module for looking up report metadata from Excel files.
"""

import os
from typing import Dict, Optional
import pandas as pd


class ReportLookupError(Exception):
    """Exception raised for report lookup failures."""
    pass


class ReportLookup:
    """
    Manages lookup of report metadata (lineage, cube type, etc.) from Excel files.
    
    This class reads Excel files containing report information and provides
    convenient lookups based on report code or name.
    """
    
    def __init__(self, excel_file_path: str):
        """
        Initialize the ReportLookup with an Excel file path.
        
        Args:
            excel_file_path (str): Absolute path to the Excel file containing report metadata.
                Expected columns: report code/name and lineage at minimum.
        
        Raises:
            FileNotFoundError: If the Excel file does not exist.
            ValueError: If the Excel file cannot be read or required columns are missing.
        """
        if not os.path.exists(excel_file_path):
            raise FileNotFoundError(f"Excel file not found: {excel_file_path}")
        
        self.excel_file_path = excel_file_path
        self._data = None
        self._load_excel()
    
    def _load_excel(self):
        """Load and validate the Excel file."""
        try:
            # Read the Excel file
            self._data = pd.read_excel(self.excel_file_path)
            
            # Validate that required columns exist
            if self._data.empty:
                raise ValueError("Excel file is empty")
            
            # Print available columns for debugging
            print(f"Available columns: {list(self._data.columns)}")
            
        except Exception as e:
            raise ValueError(f"Error reading Excel file: {e}")
    
    def get_lineage_by_report_code(self, report_code: str) -> str:
        """
        Look up the lineage for a report by its report code.
        
        Args:
            report_code (str): The report code to look up.
        
        Returns:
            str: The lineage path for the report.
        
        Raises:
            ReportLookupError: If the report code is not found.
        """
        if self._data is None:
            raise ReportLookupError("Report data not loaded")
        
        # Try to find the column that contains report codes
        # Common column names could be: "Report Code", "ReportCode", "Code", etc.
        report_code_columns = [col for col in self._data.columns if 'code' in col.lower()]
        
        if not report_code_columns:
            raise ReportLookupError(f"Could not find report code column. Available columns: {list(self._data.columns)}")
        
        report_code_column = report_code_columns[0]
        
        # Try to find the lineage column
        # Check for 'location' columns
        lineage_columns = [col for col in self._data.columns if 'location' in col.lower()]
        
        if not lineage_columns:
            raise ReportLookupError(f"Could not find location column. Available columns: {list(self._data.columns)}")
        
        lineage_column = lineage_columns[0]
        
        # Search for the report code
        matches = self._data[self._data[report_code_column].astype(str).str.strip() == report_code.strip()]
        
        if matches.empty:
            raise ReportLookupError(f"Report code '{report_code}' not found in {self.excel_file_path}")
        
        lineage = matches.iloc[0][lineage_column]
        
        if pd.isna(lineage):
            raise ReportLookupError(f"Lineage is empty for report code '{report_code}'")
        
        # Clean up the lineage path: normalize to double backslashes without spaces
        lineage_str = str(lineage).strip()
        # Remove spaces around backslashes and ensure double backslashes for the API
        # Replace patterns like " \ " with "\\"
        lineage_str = lineage_str.replace(" \\ ", "\\")  # Handle escaped backslashes
        
        return lineage_str
    
    