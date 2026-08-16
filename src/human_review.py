from typing import Dict, Any, List
import sys

class HumanReview:
    """Interactive review workflow for generated sections."""
    
    def __init__(self):
        self.approved_sections = {}
        self.rejected_sections = []
        
    def review_section(self, section_name: str, content: str, context: Dict[str, Any]) -> bool:
        """Display section and get user approval."""
        print("\n" + "="*80)
        print(f"REVIEWING: {section_name}")
        print("="*80)
        print("\nCONTENT:")
        print("-"*40)
        print(content)
        print("-"*40)
        print("\nUNDERLYING DATA:")
        print("-"*40)
        for key, value in context.items():
            if key not in ['section', 'instructions']:
                print(f"  {key}: {value}")
        print("-"*40)
        
        while True:
            response = input("\n[approve/regenerate/exit]: ").strip().lower()
            if response == 'approve':
                self.approved_sections[section_name] = content
                return True
            elif response == 'regenerate':
                return False
            elif response == 'exit':
                print("Exiting review process...")
                sys.exit(0)
            else:
                print("Please type 'approve', 'regenerate', or 'exit'")
    
    def review_all(self, sections: Dict[str, str], contexts: Dict[str, Any]) -> Dict[str, str]:
        """Review all sections, regenerate as needed."""
        final_sections = {}
        
        section_names = list(sections.keys())
        
        for section_name in section_names:
            context = contexts.get(section_name, {})
            current_content = sections[section_name]
            
            while True:
                approved = self.review_section(section_name, current_content, context)
                if approved:
                    final_sections[section_name] = current_content
                    break
                else:
                    print(f"\nRegenerating {section_name}...")
                    current_content = sections[section_name]
        
        return final_sections


HumanReviewer = HumanReview