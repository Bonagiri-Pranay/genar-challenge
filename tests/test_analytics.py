import unittest
import pandas as pd
from pathlib import Path
import sys
import os

# Add src to path
src_dir = str(Path(__file__).resolve().parent.parent / 'src')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

try:
    from data_loader import DataLoader  # type: ignore # pyrefly: disable
    from analytics import AnalyticsEngine, TextAnalytics  # type: ignore # pyrefly: disable
except ImportError:
    from src.data_loader import DataLoader  # type: ignore # pyrefly: disable
    from src.analytics import AnalyticsEngine, TextAnalytics  # type: ignore # pyrefly: disable



class TestAnalytics(unittest.TestCase):
    """Test cases for AnalyticsEngine class."""
    
    def setUp(self):
        """Create a small test dataset."""
        self.test_data = pd.DataFrame({
            'safetyreportid': [1, 2, 2, 3],
            'patient_patientonsetage': [25, 70, 70, 45],
            'patient_patientsex': ['male', 'female', 'female', 'male'],
            'occurcountry': ['US', 'UK', 'UK', 'US'],
            'patient_reaction_reactionmeddraft': ['Headache', 'Fever', 'Fever', 'Headache'],
            'seriousnessdeath': ['', '1', '', ''],
            'seriousnesshospitalization': ['', '', '1', '1'],
            'patient_reaction_reactionoutcome': ['Recovered/Resolved', 'Fatal', 'Fatal', 'Recovering'],
            'receivedate': ['2024-01-01', '2024-02-01', '2024-02-01', '2024-03-01']
        })
        
        # Save to temporary file
        self.test_file = Path('test_data.csv')
        self.test_data.to_csv(self.test_file, index=False)
        
    def tearDown(self):
        """Clean up test files."""
        if self.test_file.exists():
            self.test_file.unlink()
    
    def test_loader(self):
        """Test data loading."""
        loader = DataLoader(str(self.test_file))
        df = loader.load()
        self.assertEqual(len(df), 4)
        
    def test_total_cases(self):
        """Test total cases count."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        self.assertEqual(engine.total_cases(), 3)  # 3 unique case IDs
    
    def test_serious_split(self):
        """Test serious vs non-serious split."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        split = engine.serious_vs_non_serious()
        self.assertEqual(split['serious'], 2)  # Cases 2 and 3 are serious
        self.assertEqual(split['non_serious'], 1)  # Case 1 is non-serious
    
    def test_sex_distribution(self):
        """Test sex distribution."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        sex = engine.sex_distribution()
        self.assertEqual(sex['male'], 2)
        self.assertEqual(sex['female'], 1)

    def test_age_distribution(self):
        """Test age distribution calculation."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        age_dist = engine.age_distribution()
        self.assertIn('18-44', age_dist)
        self.assertEqual(age_dist['18-44'], 1)  # Case 1 (age 25)
        self.assertEqual(age_dist['65+'], 1)    # Case 2 (age 70)

    def test_country_distribution(self):
        """Test country distribution calculation."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        country_dist = engine.country_distribution()
        self.assertEqual(country_dist.get('US'), 2)
        self.assertEqual(country_dist.get('UK'), 1)

    def test_reaction_frequencies(self):
        """Test reaction frequency counts."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        reactions = engine.reaction_frequencies()
        self.assertEqual(reactions.get('Fever'), 2)
        self.assertEqual(reactions.get('Headache'), 2)

    def test_outcome_distribution(self):
        """Test outcome distribution."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        outcomes = engine.outcome_distribution()
        # Check that outcomes are standardized
        self.assertIn('recovered/resolved', outcomes)
        self.assertIn('fatal', outcomes)
        self.assertEqual(outcomes['fatal'], 1)  # 1 unique case with fatal outcome


    def test_temporal_trends(self):
        """Test temporal trends calculation."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        trends = engine.temporal_trends()
        self.assertEqual(len(trends), 3)  # 3 unique months
        self.assertIn('2024-01', trends)
        self.assertIn('2024-02', trends)
        self.assertIn('2024-03', trends)

    def test_get_all_analytics(self):
        """Test fetching complete analytics dictionary."""
        loader = DataLoader(str(self.test_file))
        loader.load()
        engine = AnalyticsEngine(loader)
        all_analytics = engine.get_all_analytics()
        self.assertIn('total_cases', all_analytics)
        self.assertIn('serious_split', all_analytics)
        self.assertIn('reporting_period', all_analytics)
        self.assertEqual(all_analytics['total_cases'], 3)


class TestTextAnalytics(unittest.TestCase):
    """Test cases for TextAnalytics class."""

    def setUp(self):
        self.analytics = TextAnalytics()

    def test_compute_word_count(self):
        sample_text = "Generative AI is transforming knowledge management systems."
        self.assertEqual(self.analytics.compute_word_count(sample_text), 7)

    def test_compute_word_count_empty(self):
        self.assertEqual(self.analytics.compute_word_count(""), 0)
        self.assertEqual(self.analytics.compute_word_count(None), 0)

    def test_compute_character_count(self):
        sample_text = "Hello world!"
        self.assertEqual(self.analytics.compute_character_count(sample_text), 12)

    def test_compute_character_count_empty(self):
        self.assertEqual(self.analytics.compute_character_count(""), 0)

    def test_compute_sentence_count(self):
        sample_text = "First sentence. Second sentence! Is this the third sentence?"
        self.assertEqual(self.analytics.compute_sentence_count(sample_text), 3)

    def test_compute_sentence_count_single(self):
        sample_text = "This is one sentence."
        self.assertEqual(self.analytics.compute_sentence_count(sample_text), 1)

    def test_compute_sentence_count_multiple(self):
        sample_text = "Hello! How are you? I am fine."
        self.assertEqual(self.analytics.compute_sentence_count(sample_text), 3)

    def test_compute_lexical_diversity(self):
        sample_text = "the quick brown fox jumps over the lazy dog"
        expected_diversity = round(8 / 9, 4)
        self.assertEqual(self.analytics.compute_lexical_diversity(sample_text), expected_diversity)

    def test_compute_lexical_diversity_empty(self):
        self.assertEqual(self.analytics.compute_lexical_diversity(""), 0.0)

    def test_analyze_text(self):
        sample_text = "Artificial intelligence enables rapid text synthesis. Content analytics provides key insights."
        metrics = self.analytics.analyze_text(sample_text)
        self.assertIn("word_count", metrics)
        self.assertEqual(metrics["word_count"], 11)
        self.assertEqual(metrics["sentence_count"], 2)
        self.assertIn("lexical_diversity", metrics)
        self.assertIn("average_word_length", metrics)

    def test_analyze_text_empty(self):
        metrics = self.analytics.analyze_text("")
        self.assertEqual(metrics["word_count"], 0)
        self.assertEqual(metrics["sentence_count"], 0)

    def test_analyze_text_none(self):
        metrics = self.analytics.analyze_text(None)
        self.assertEqual(metrics["word_count"], 0)
        self.assertEqual(metrics["character_count"], 0)

    def test_avg_word_length(self):
        sample_text = "This is a test"
        metrics = self.analytics.analyze_text(sample_text)
        self.assertEqual(metrics["average_word_length"], 2.75)  # (4+2+1+4)/4 = 2.75



if __name__ == '__main__':
    unittest.main()