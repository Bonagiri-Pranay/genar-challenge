import pandas as pd
from typing import Dict, Optional
from pathlib import Path

class DataLoader:
    """Load and preprocess the ICSR dataset."""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.df = None
        self.unique_cases = None
        
    def load(self) -> pd.DataFrame:
        """Load CSV and perform initial preprocessing."""
        self.df = pd.read_csv(self.file_path)
        self._preprocess()
        return self.df
    
    def _preprocess(self) -> None:
        """Clean and standardize the data."""
        # Handle missing values
        self.df = self.df.fillna({
            'patient_patientonsetage': 0,
            'patient_patientsex': 'unknown',
            'occurcountry': 'unknown',
            'patient_reaction_reactionoutcome': 'unknown'
        })
        
        # Standardize date format
        if 'receivedate' in self.df.columns:
            self.df['receivedate'] = pd.to_datetime(self.df['receivedate'])
        
        # Create unique case identifier
        self.df['case_id'] = self.df['safetyreportid']
        
        # Cache unique cases
        self.unique_cases = self.df.drop_duplicates(subset=['case_id'])
    
    def get_all_cases(self) -> pd.DataFrame:
        """Return all rows (including multiple reaction rows per case)."""
        return self.df
    
    def get_unique_cases(self) -> pd.DataFrame:
        """Return one row per unique case (deduplicated)."""
        if self.unique_cases is None:
            self.unique_cases = self.df.drop_duplicates(subset=['case_id'])
        return self.unique_cases
    
    def get_reporting_period(self) -> Dict[str, str]:
        """Extract start and end dates from the data."""
        if 'receivedate' in self.df.columns:
            min_date = self.df['receivedate'].min()
            max_date = self.df['receivedate'].max()
            return {
                'start': min_date.strftime('%Y-%m-%d'),
                'end': max_date.strftime('%Y-%m-%d')
            }
        return {'start': 'Unknown', 'end': 'Unknown'}