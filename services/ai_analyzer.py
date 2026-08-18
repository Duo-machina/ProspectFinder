"""
AI analyzer service for analyzing company data and detecting complex patterns.
Supports Groq (default), OpenAI, and Anthropic models.
"""
import os
import json
from typing import Dict, List
from django.conf import settings


class AIAnalyzer:
    """AI-powered analysis of company data"""
    
    def __init__(self):
        self.provider = getattr(settings, 'LLM_PROVIDER', 'groq').lower()
        self.api_key = getattr(settings, 'LLM_API_KEY', '') or getattr(settings, 'GROQ_API_KEY', '')
        self.model = getattr(settings, 'LLM_MODEL', 'llama-3.3-70b-versatile')
    
    def analyze_company(self, context: Dict) -> Dict:
        """
        Analyze company data using AI to detect complex patterns and signals.
        """
        try:
            prompt = self._build_analysis_prompt(context)
            
            if self.provider == 'groq':
                return self._analyze_with_groq(prompt)
            elif self.provider == 'openai':
                return self._analyze_with_openai(prompt)
            else:
                return self._analyze_with_groq(prompt)
                
        except Exception as e:
            print(f"Error in AI analysis: {str(e)}")
            return {'buying_signals': [], 'error': str(e)}
    
    def _build_analysis_prompt(self, context: Dict) -> str:
        """Build analysis prompt for AI"""
        prompt = f"""
Analyze the following company information and perform a Preliminary Technical Audit. 
Identify buying signals that indicate they may need automation, software development, or AI services.

Company: {context.get('company_name', 'Unknown')}
Industry: {context.get('industry', 'Unknown')}
Description: {context.get('description', '')}
Business Description: {context.get('business_description', '')}
Services: {', '.join(context.get('services', []))}
Open Positions: {', '.join(context.get('careers', []))}

Your goal is to provide a "Preliminary Audit" that makes the prospect feel you have already started analyzing their business.

1. Identify specific buying signals:
- Expansion or growth indicators
- Technology limitations or needs
- Operational challenges
- Digital transformation initiatives
- Process automation opportunities
- Customer service or support challenges

2. Perform a Preliminary Audit:
- Observed Bottlenecks: Based on the data, where is the likely manual overhead?
- Hypothesized Leakage: Where are they likely losing efficiency or leads?
- Audit Focus: What specifically should a full "Pluggedspace Scoping Audit" investigate for this company?

Return ONLY a valid JSON response with the following exact structure:
{{
    "buying_signals": [
        {{
            "type": "signal_type",
            "title": "Signal Title",
            "description": "Detailed description of the signal",
            "confidence": 0.8
        }}
    ],
    "preliminary_audit": {{
        "observed_bottlenecks": "Detailed analysis of observed friction points",
        "hypothesized_leakage": "Where efficiency or revenue is likely leaking",
        "audit_focus": "What a full Scoping Audit would target specifically"
    }},
    "identified_problems": ["problem1", "problem2"],
    "recommended_solution": "Pluggedspace Scoping Audit / Technical Diagnosis",
    "outreach_angle": "Suggested approach for outreach that references the preliminary audit"
}}
"""
        return prompt

    def _analyze_with_groq(self, prompt: str) -> Dict:
        """Analyze using Groq API"""
        try:
            # Try official groq SDK first, fallback to OpenAI client with Groq base URL
            try:
                from groq import Groq
                client = Groq(api_key=self.api_key)
            except ImportError:
                import openai
                client = openai.OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.groq.com/openai/v1"
                )

            create_kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a business analyst specializing in identifying buying signals for software and automation services. Respond ONLY with a valid JSON object."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2,
                "response_format": {"type": "json_object"}
            }

            import time, re
            max_retries = 5
            response = None
            for attempt in range(max_retries):
                try:
                    response = client.chat.completions.create(**create_kwargs)
                    break
                except Exception as api_err:
                    err_str = str(api_err)
                    if ('429' in err_str or 'rate_limit' in err_str.lower() or 'too many requests' in err_str.lower()) and attempt < max_retries - 1:
                        match = re.search(r'try again in ([\d\.]+)s', err_str, re.IGNORECASE)
                        sleep_time = float(match.group(1)) + 0.5 if match else (attempt + 1) * 3
                        print(f"Groq API rate limit reached (attempt {attempt + 1}/{max_retries}). Sleeping {sleep_time:.1f}s...")
                        time.sleep(sleep_time)
                    else:
                        raise api_err

            content = response.choices[0].message.content
            return json.loads(content)

        except Exception as e:
            print(f"Groq API error: {str(e)}")
            return {'buying_signals': [], 'error': str(e)}

    def _analyze_with_openai(self, prompt: str) -> Dict:
        """Analyze using OpenAI API"""
        try:
            import openai
            
            client = openai.OpenAI(api_key=self.api_key)
            
            create_kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are a business analyst specializing in identifying buying signals for software and automation services."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3,
                "response_format": {"type": "json_object"}
            }

            import time, re
            max_retries = 5
            response = None
            for attempt in range(max_retries):
                try:
                    response = client.chat.completions.create(**create_kwargs)
                    break
                except Exception as api_err:
                    err_str = str(api_err)
                    if ('429' in err_str or 'rate_limit' in err_str.lower() or 'too many requests' in err_str.lower()) and attempt < max_retries - 1:
                        match = re.search(r'try again in ([\d\.]+)s', err_str, re.IGNORECASE)
                        sleep_time = float(match.group(1)) + 0.5 if match else (attempt + 1) * 3
                        print(f"OpenAI/LLM API rate limit reached (attempt {attempt + 1}/{max_retries}). Sleeping {sleep_time:.1f}s...")
                        time.sleep(sleep_time)
                    else:
                        raise api_err

            return json.loads(response.choices[0].message.content)

        except Exception as e:
            print(f"OpenAI API error: {str(e)}")
            return {'buying_signals': [], 'error': str(e)}
    
    def generate_lead_score_analysis(self, company_data: Dict, evidence: List[Dict]) -> Dict:
        """
        Generate detailed lead scoring analysis using AI.
        """
        try:
            prompt = f"""
Analyze the following company information and evidence to generate a lead score (0-20) based on:
- Problem fit (0-5): How well their problems match our services
- Company fit (0-5): Company size, industry, technology maturity
- Decision maker fit (0-5): Availability of decision makers
- Timing fit (0-5): Urgency and buying signals

Company: {company_data.get('name', 'Unknown')}
Industry: {company_data.get('industry', 'Unknown')}
Description: {company_data.get('description', '')}

Evidence:
{self._format_evidence(evidence)}

Return ONLY a valid JSON response with:
{{
    "problem_fit": 4,
    "company_fit": 5,
    "decision_maker_fit": 3,
    "timing_fit": 5,
    "reasoning": "Explanation for each score",
    "identified_problem": "Primary problem identified",
    "recommended_solution": "Recommended Pluggedspace solution",
    "outreach_angle": "Suggested outreach approach"
}}
"""
            if self.provider == 'groq':
                return self._analyze_with_groq(prompt)
            elif self.provider == 'openai':
                return self._analyze_with_openai(prompt)
            else:
                return self._analyze_with_groq(prompt)
                
        except Exception as e:
            print(f"Error in lead score analysis: {str(e)}")
            return {'error': str(e)}
    
    def _format_evidence(self, evidence: List[Dict]) -> str:
        """Format evidence for prompt"""
        formatted = []
        for item in evidence:
            formatted.append(f"- {item.get('evidence_type', 'Unknown')}: {item.get('description', '')}")
        return '\n'.join(formatted)
