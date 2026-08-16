from typing import Dict, Any, List

class ContextBuilder:
    """Build focused context packets for each section."""
    
    def __init__(self, analytics: Dict[str, Any]):
        self.analytics = analytics
        
    def build_reporting_period_context(self) -> Dict[str, str]:
        """Context for reporting period section."""
        period = self.analytics.get('reporting_period', {})
        return {
            'section': 'Reporting Period',
            'start_date': period.get('start', 'Unknown'),
            'end_date': period.get('end', 'Unknown'),
            'instructions': """
            Report the reporting period clearly. 
            Format: "This report covers [start_date] to [end_date]."
            Include the data cut-off date.
            """
        }
    
    def build_narrative_context(self) -> Dict[str, Any]:
        """Context for narrative summary section."""
        serious_split = self.analytics.get('serious_split', {})
        reactions = self.analytics.get('reactions', {})
        
        top_reactions = list(reactions.items())[:5]
        
        return {
            'section': 'Narrative Summary and Analysis',
            'total_cases': self.analytics.get('total_cases', 0),
            'serious_cases': serious_split.get('serious', 0),
            'non_serious_cases': serious_split.get('non_serious', 0),
            'top_reactions': top_reactions,
            'instructions': """
            Summarize the data above in a regulatory, neutral tone.
            Use only the numbers provided.
            Do not infer safety conclusions not present in the data.
            Format as a narrative paragraph.
            """
        }
    
    def build_cases_summary_context(self) -> Dict[str, Any]:
        """Context for summary analysis of cases."""
        serious_split = self.analytics.get('serious_split', {})
        age_dist = self.analytics.get('age_distribution', {})
        sex_dist = self.analytics.get('sex_distribution', {})
        country_dist = self.analytics.get('country_distribution', {})
        
        return {
            'section': 'Summary Analysis of Cases',
            'total_cases': self.analytics.get('total_cases', 0),
            'serious_cases': serious_split.get('serious', 0),
            'non_serious_cases': serious_split.get('non_serious', 0),
            'age_distribution': age_dist,
            'sex_distribution': sex_dist,
            'country_distribution': country_dist,
            'instructions': """
            Present the case summary data in a structured format.
            Use tables or bulleted lists for clarity.
            Include percentages alongside counts.
            """
        }
    
    def build_reaction_context(self) -> Dict[str, Any]:
        """Context for reaction analysis section."""
        reactions = self.analytics.get('reactions', {})
        serious_reactions = self.analytics.get('serious_reactions', {})
        
        return {
            'section': 'Reaction/Adverse Event Analysis',
            'all_reactions': list(reactions.items())[:10],
            'serious_reactions': list(serious_reactions.items())[:10],
            'instructions': """
            Analyze the reaction data.
            List the most frequent reactions.
            Distinguish between all reactions and serious reactions.
            Note any patterns or trends.
            """
        }
    
    def build_serious_context(self) -> Dict[str, Any]:
        """Context for serious cases section."""
        serious_split = self.analytics.get('serious_split', {})
        outcomes = self.analytics.get('outcomes', {})
        total = self.analytics.get('total_cases', 0)
        
        serious = serious_split.get('serious', 0)
        fatal = outcomes.get('fatal', 0)
        
        return {
            'section': 'Serious Cases / 15-Day Alerts',
            'serious_cases': serious,
            'fatal_cases': fatal,
            'non_fatal_serious': serious - fatal,
            'serious_percentage': round((serious / total * 100), 1) if total > 0 else 0,
            'instructions': """
            Summarize serious cases.
            Note that all serious cases qualify as 15-day Alert reports.
            Include fatal vs non-fatal breakdown.
            """
        }
    
    def build_trends_context(self) -> Dict[str, Any]:
        """Context for trends section."""
        temporal = self.analytics.get('temporal_trends', {})
        reactions = self.analytics.get('reactions', {})
        
        monthly_data = {k: v for k, v in temporal.items() if 'Q' not in k}
        
        return {
            'section': 'Trends and Important Observations',
            'monthly_counts': monthly_data,
            'top_reactions': list(reactions.items())[:5],
            'instructions': """
            Identify patterns in the data:
            - Monthly trends in case volume
            - Any notable patterns in reactions
            - Demographic patterns
            Present observations without making safety conclusions.
            """
        }
    
    def build_actions_context(self) -> Dict[str, str]:
        """Context for history of actions section."""
        return {
            'section': 'History of Actions',
            'instructions': """
            State clearly: "No history of safety-related actions was provided for this exercise."
            Do not invent any actions.
            """
        }
    
    def build_index_context(self) -> Dict[str, str]:
        """Context for case index section."""
        return {
            'section': 'Case Index/Listing',
            'instructions': """
            State that a detailed case listing is available.
            List key fields included in the listing.
            Format as a structured reference.
            """
        }