import pandas as pd
from typing import Dict, List, Any
from collections import Counter
import re

class AnalyticsEngine:
    """All deterministic analysis - no LLM involvement."""
    
    def __init__(self, data_loader):
        self.loader = data_loader
        self.cases = data_loader.get_unique_cases()
        self.all_rows = data_loader.get_all_cases()
        self.period = data_loader.get_reporting_period()
        
    def total_cases(self) -> int:
        """Total unique cases."""
        return len(self.cases)
    
    def serious_vs_non_serious(self) -> Dict[str, int]:
        """Count serious vs non-serious cases."""
        serious_cols = [
            'seriousnessdeath',
            'seriousnesslifethreatening',
            'seriousnesshospitalization',
            'seriousnessdisabling',
            'seriousnesscongenitalanomali',
            'seriousnessother'
        ]
        
        cases_df = self.cases.copy()
        def is_serious(row):
            for col in serious_cols:
                if col in row:
                    val = str(row[col]).strip().lower().rstrip('.0')
                    if val and val not in ['', 'nan', 'none', '0', 'false', 'no']:
                        return True
            return False
        
        cases_df['_serious'] = cases_df.apply(is_serious, axis=1)
        serious_count = cases_df['_serious'].sum()
        non_serious = len(cases_df) - serious_count
        
        return {
            'serious': int(serious_count),
            'non_serious': int(non_serious)
        }

    
    def age_distribution(self, buckets: List[str] = None) -> Dict[str, int]:
        """Age distribution in buckets."""
        if buckets is None:
            buckets = ['0-17', '18-44', '45-64', '65+']
        
        age_col = 'patient_patientonsetage'
        if age_col not in self.cases.columns:
            return {bucket: 0 for bucket in buckets}
        
        ages = self.cases[age_col].fillna(0)
        
        def bucket_age(age):
            if pd.isna(age) or age < 0:
                return 'Unknown'
            elif age < 18:
                return '0-17'
            elif age < 45:
                return '18-44'
            elif age < 65:
                return '45-64'
            else:
                return '65+'
        
        bucket_counts = Counter(self.cases[age_col].apply(bucket_age))
        
        result = {bucket: bucket_counts.get(bucket, 0) for bucket in buckets}
        result['Unknown'] = bucket_counts.get('Unknown', 0)
        
        return result
    
    def sex_distribution(self) -> Dict[str, int]:
        """Count by sex."""
        sex_col = 'patient_patientsex'
        if sex_col not in self.cases.columns:
            return {'male': 0, 'female': 0, 'unknown': len(self.cases)}
        
        sex_counts = Counter(self.cases[sex_col].fillna('unknown').str.lower())
        return {
            'male': sex_counts.get('male', 0),
            'female': sex_counts.get('female', 0),
            'unknown': sex_counts.get('unknown', 0) + sex_counts.get('', 0)
        }
    
    def country_distribution(self, top_n: int = 10) -> Dict[str, int]:
        """Top N countries."""
        country_col = 'occurcountry'
        if country_col not in self.cases.columns:
            return {}
        
        countries = self.cases[country_col].fillna('unknown')
        country_counts = Counter(countries)
        
        return dict(country_counts.most_common(top_n))
    
    def reaction_frequencies(self, top_n: int = 20) -> Dict[str, int]:
        """Most frequent reactions."""
        reaction_col = 'patient_reaction_reactionmeddraft'
        if reaction_col not in self.all_rows.columns:
            return {}
        
        reactions = self.all_rows[reaction_col].dropna()
        reaction_counts = Counter(reactions)
        return dict(reaction_counts.most_common(top_n))
    
    def serious_reactions(self, top_n: int = 20) -> Dict[str, int]:
        """Most frequent reactions in serious cases."""
        serious_cols = [
            'seriousnessdeath',
            'seriousnesslifethreatening',
            'seriousnesshospitalization',
            'seriousnessdisabling',
            'seriousnesscongenitalanomali',
            'seriousnessother'
        ]
        
        all_rows_df = self.all_rows.copy()
        def is_serious(row):
            for col in serious_cols:
                if col in row:
                    val = str(row[col]).strip().lower().rstrip('.0')
                    if val and val not in ['', 'nan', 'none', '0', 'false', 'no']:
                        return True
            return False
        
        all_rows_df['_serious'] = all_rows_df.apply(is_serious, axis=1)
        serious_df = all_rows_df[all_rows_df['_serious']]

        
        reaction_col = 'patient_reaction_reactionmeddraft'
        if reaction_col not in serious_df.columns:
            return {}
        
        reactions = serious_df[reaction_col].dropna()
        reaction_counts = Counter(reactions)
        return dict(reaction_counts.most_common(top_n))
    
    def outcome_distribution(self) -> Dict[str, int]:
        """Distribution of outcomes."""
        outcome_col = 'patient_reaction_reactionoutcome'
        if outcome_col not in self.cases.columns:
            return {}
        
        outcomes = self.cases[outcome_col].fillna('unknown')
        outcome_counts = Counter(outcomes)
        
        label_map = {
            'Recovered/Resolved': 'recovered/resolved',
            'Resolved': 'recovered/resolved',
            'Recovering': 'recovering',
            'Resolving': 'recovering',
            'Not recovered': 'not recovered',
            'Fatal': 'fatal',
            'Unknown': 'unknown'
        }
        
        standardized = {}
        for label, count in outcome_counts.items():
            if label in label_map:
                key = label_map[label]
            else:
                key = str(label).lower().strip()
            standardized[key] = standardized.get(key, 0) + count
        
        return standardized
    
    def temporal_trends(self) -> Dict[str, int]:
        """Monthly case counts."""
        date_col = 'receivedate'
        if date_col not in self.cases.columns:
            return {}
        
        dates = pd.to_datetime(self.cases[date_col])
        month_counts = dates.dt.to_period('M').value_counts().sort_index()
        
        return {str(k): int(v) for k, v in month_counts.items()}
    
    def get_all_analytics(self) -> Dict[str, Any]:
        """Return all analytics in one dictionary."""
        return {
            'reporting_period': self.period,
            'total_cases': self.total_cases(),
            'serious_split': self.serious_vs_non_serious(),
            'age_distribution': self.age_distribution(),
            'sex_distribution': self.sex_distribution(),
            'country_distribution': self.country_distribution(),
            'reactions': self.reaction_frequencies(),
            'serious_reactions': self.serious_reactions(),
            'outcomes': self.outcome_distribution(),
            'temporal_trends': self.temporal_trends()
        }


class TextAnalytics:
    """Text analytics utilities for report content validation."""
    
    def __init__(self):
        pass
    
    def compute_word_count(self, text: str) -> int:
        """
        Compute the number of words in a text string.
        
        Args:
            text: Input text string
            
        Returns:
            Word count
        """
        if not text or not isinstance(text, str):
            return 0
        words = re.findall(r'\b\w+\b', text)
        return len(words)
    
    def compute_character_count(self, text: str) -> int:
        """
        Compute the number of characters in a text string.
        
        Args:
            text: Input text string
            
        Returns:
            Character count
        """
        if not text or not isinstance(text, str):
            return 0
        return len(text)
    
    def compute_sentence_count(self, text: str) -> int:
        """
        Compute the number of sentences in a text string.
        
        Args:
            text: Input text string
            
        Returns:
            Sentence count
        """
        if not text or not isinstance(text, str):
            return 0
        # Split by sentence-ending punctuation
        sentences = re.split(r'[.!?]+', text)
        # Remove empty strings
        sentences = [s for s in sentences if s.strip()]
        return len(sentences)
    
    def compute_lexical_diversity(self, text: str) -> float:
        """
        Compute lexical diversity (type-token ratio) of a text.
        
        Args:
            text: Input text string
            
        Returns:
            Lexical diversity ratio (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return 0.0
        
        unique_words = set(words)
        return round(len(unique_words) / len(words), 4)
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Perform comprehensive text analysis.
        
        Args:
            text: Input text string
            
        Returns:
            Dictionary with all metrics
        """
        return {
            'word_count': self.compute_word_count(text),
            'character_count': self.compute_character_count(text),
            'sentence_count': self.compute_sentence_count(text),
            'lexical_diversity': self.compute_lexical_diversity(text),
            'average_word_length': self._compute_avg_word_length(text)
        }
    
    def _compute_avg_word_length(self, text: str) -> float:
        """Compute average word length."""
        if not text or not isinstance(text, str):
            return 0.0
        
        words = re.findall(r'\b\w+\b', text)
        if not words:
            return 0.0
        
        total_length = sum(len(word) for word in words)
        return round(total_length / len(words), 2)