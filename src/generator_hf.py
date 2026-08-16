"""
Hugging Face Transformer-based section generator.
Uses open-source models instead of OpenAI API.
"""

from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from typing import Dict, Any, Optional, List
import json
import time

class HuggingFaceGenerator:
    """
    Section generator using Hugging Face transformers.
    Supports multiple open-source models.
    """
    
    def __init__(
        self, 
        model_name: str = "microsoft/Phi-3-mini-4k-instruct",
        device: Optional[str] = None,
        quantize: bool = True,
        max_length: int = 2048
    ):
        """
        Initialize the Hugging Face generator.
        
        Args:
            model_name: Model identifier from Hugging Face
            device: 'cuda', 'cpu', or None (auto-detect)
            quantize: Use 8-bit quantization for memory efficiency
            max_length: Maximum generation length
        """
        self.model_name = model_name
        self.max_length = max_length
        
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        print(f"Loading model: {model_name}")
        print(f"Device: {self.device}")
        print(f"Quantization: {quantize}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True
        )
        
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        if quantize and self.device == "cuda":
            try:
                from transformers import BitsAndBytesConfig
                quantization_config = BitsAndBytesConfig(
                    load_in_8bit=True,
                    llm_int8_threshold=6.0
                )
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    quantization_config=quantization_config,
                    device_map="auto",
                    trust_remote_code=True
                )
            except ImportError:
                print("BitsAndBytes not available, loading without quantization")
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    device_map="auto" if self.device == "cuda" else None,
                    trust_remote_code=True
                )
        else:
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None,
                trust_remote_code=True
            )
        
        self.pipeline = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            device_map="auto" if self.device == "cuda" else None,
            max_new_tokens=512,
            temperature=0.3,
            do_sample=True,
            top_p=0.95,
            repetition_penalty=1.1
        )
        
        print("Model loaded successfully")
        
    def generate_section(
        self, 
        context: Dict[str, Any],
        section_name: Optional[str] = None
    ) -> str:
        """
        Generate a single section using the Hugging Face model.
        """
        if section_name is None:
            section_name = context.get('section', 'Report Section')
        
        system_prompt = self._build_system_prompt(context)
        user_prompt = self._build_user_prompt(context)
        
        formatted_prompt = self._format_chat_prompt(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )
        
        try:
            response = self._generate(formatted_prompt)
            return response.strip()
        except Exception as e:
            print(f"Error generating section {section_name}: {str(e)}")
            return f"[Error generating section: {str(e)}]"
    
    def _format_chat_prompt(self, system_prompt: str, user_prompt: str) -> str:
        """Format prompt for the specific model's chat format."""
        model_lower = self.model_name.lower()
        
        if "phi" in model_lower:
            return f"""<|system|>
{system_prompt}
<|end|>
<|user|>
{user_prompt}
<|end|>
<|assistant|>"""
        
        elif "mistral" in model_lower:
            return f"<s>[INST] {system_prompt}\n\n{user_prompt} [/INST]"
        
        elif "llama" in model_lower:
            return f"""<s>[INST] <<SYS>>
{system_prompt}
<</SYS>>

{user_prompt} [/INST]"""
        
        else:
            return f"[System]: {system_prompt}\n\n[User]: {user_prompt}\n\n[Assistant]:"
    
    def _generate(self, prompt: str) -> str:
        """Generate text using the pipeline."""
        output = self.pipeline(
            prompt,
            max_new_tokens=512,
            temperature=0.3,
            do_sample=True,
            top_p=0.95,
            repetition_penalty=1.1,
            pad_token_id=self.tokenizer.eos_token_id
        )
        
        generated = output[0]['generated_text']
        
        if generated.startswith(prompt):
            generated = generated[len(prompt):]
        
        return generated
    
    def _build_system_prompt(self, context: Dict[str, Any]) -> str:
        """Build system prompt for the model."""
        section = context.get('section', 'Report Section')
        
        return f"""You are a regulatory medical writer preparing a PADER (Periodic Adverse Drug Experience Report).

Your task: Write the "{section}" section.

GUIDING PRINCIPLES:
1. USE ONLY the data provided - do not invent numbers
2. Maintain a neutral, objective, regulatory tone
3. Do not make safety conclusions unless explicitly supported
4. Use clear, professional language
5. Format appropriately (paragraphs, bullet lists, tables)

CRITICAL: Every number you mention must come from the data provided.
If you don't have data for something, don't mention it."""
    
    def _build_user_prompt(self, context: Dict[str, Any]) -> str:
        """Build user prompt with context data."""
        section = context.get('section', 'Report Section')
        
        data = {
            k: v for k, v in context.items() 
            if k not in ['section', 'instructions']
        }
        data_str = json.dumps(data, indent=2, default=str)
        
        instructions = context.get(
            'instructions', 
            f'Write the "{section}" section based on the data provided.'
        )
        
        return f"""Section: {section}

Data (USE ONLY THESE NUMBERS):
{data_str}

Instructions:
{instructions}

Write the "{section}" section now:"""
    
    def generate_all_sections(
        self, 
        contexts: List[Dict[str, Any]]
    ) -> Dict[str, str]:
        """
        Generate all sections sequentially.
        """
        results = {}
        total = len(contexts)
        
        for i, context in enumerate(contexts, 1):
            section_name = context.get('section', f'Section {i}')
            print(f"  [{i}/{total}] Generating: {section_name}")
            
            content = self.generate_section(context)
            results[section_name] = content
            
            time.sleep(0.2)
            
        return results

            
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text using prompt."""
        return self._generate(prompt)


class LightweightGenerator(HuggingFaceGenerator):
    """Lightweight version using gpt2 / Phi-3-mini for faster inference."""
    
    def __init__(self, device: Optional[str] = None, quantize: bool = False, model_name: str = "gpt2"):
        super().__init__(
            model_name=model_name,
            device=device,
            quantize=quantize,
            max_length=2048
        )
    
    def _format_chat_prompt(self, system_prompt: str, user_prompt: str) -> str:
        """Chat formatting."""
        return f"[System]: {system_prompt}\n\n[User]: {user_prompt}\n\n[Assistant]:"


HFGenerator = HuggingFaceGenerator