"""
Section-specific prompt templates.
These are the actual prompts used by the system.
"""

NARRATIVE_SUMMARY_PROMPT = """
You are a regulatory medical writer preparing a PADER (Periodic Adverse Drug Experience Report).

Write the "Narrative Summary and Analysis" section.

Data (use ONLY these numbers):
- Reporting Period: {start_date} to {end_date}
- Total cases: {total_cases}
- Serious cases: {serious_cases} ({serious_pct}%)
- Non-serious cases: {non_serious_cases}
- Top reactions: {top_reactions}

Instructions:
Provide a narrative summary of the safety data.
Summarize the total cases, serious vs non-serious breakdown.
List the top reactions.
Maintain a neutral, regulatory tone.
Every number must come from the data above.
Do not infer safety conclusions not present in the data.
"""

REPORTING_PERIOD_PROMPT = """
You are a regulatory medical writer preparing a PADER (Periodic Adverse Drug Experience Report).

Write the "Reporting Period" section.

Data (use ONLY these numbers):
- Start date: {start_date}
- End date: {end_date}

Instructions:
Clearly state the reporting period.
Mention the data cut-off date.
Format as: "This report covers [start_date] to [end_date]."
"""

CASES_SUMMARY_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "Summary Analysis of Cases" section.

Data:
- Total cases: {total_cases}
- Serious cases: {serious_cases}
- Non-serious cases: {non_serious_cases}
- Age distribution: {age_distribution}
- Sex distribution: {sex_distribution}
- Country distribution: {country_distribution}

Instructions:
Present a structured summary of cases.
Include all data points with percentages.
Use tables or bulleted lists.
Be specific with numbers.
"""

REACTION_ANALYSIS_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "Reaction/Adverse Event Analysis" section.

Data:
- All reactions (top 10): {all_reactions}
- Serious reactions (top 10): {serious_reactions}

Instructions:
Analyze the reaction data.
List most frequent reactions for all cases.
List most frequent reactions for serious cases.
Note any patterns.
Do not infer causality.
"""

SERIOUS_CASES_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "Serious Cases / 15-Day Alerts" section.

Data:
- Serious cases: {serious_cases}
- Fatal cases: {fatal_cases}
- Non-fatal serious: {non_fatal_serious}
- Serious percentage: {serious_percentage}%

Instructions:
Summarize serious cases.
Note that all serious cases qualify as 15-day Alert reports.
Include fatal vs non-fatal breakdown.
"""

TRENDS_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "Trends and Important Observations" section.

Data:
- Monthly case counts: {monthly_counts}
- Top reactions: {top_reactions}

Instructions:
Identify patterns in the data.
Note any monthly trends.
Observe demographic patterns.
Present observations without making safety conclusions.
"""

ACTIONS_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "History of Actions" section.

Instructions:
State clearly: "No history of safety-related actions was provided for this exercise."
Do not invent any actions.
"""

INDEX_PROMPT = """
You are a regulatory medical writer preparing a PADER.

Write the "Case Index/Listing" section.

Instructions:
State that a detailed case listing is available.
List key fields included in the listing (Case ID, Reaction, Seriousness, Reporting Date, Country, Outcome).
Format as a structured reference.
"""