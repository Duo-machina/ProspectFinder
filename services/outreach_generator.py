"""
Outreach generation service for creating personalized outreach messages.
Supports Groq (default), OpenAI, and Anthropic providers.
"""
import json
from typing import Dict
from django.conf import settings


class OutreachGenerator:
    """Generate personalized outreach messages using AI"""
    
    def __init__(self):
        self.provider = getattr(settings, 'LLM_PROVIDER', 'groq').lower()
        self.api_key = getattr(settings, 'LLM_API_KEY', '') or getattr(settings, 'GROQ_API_KEY', '')
        self.model = getattr(settings, 'LLM_MODEL', 'llama-3.3-70b-versatile')
    
    def generate_outreach(self, lead, channel: str = 'email') -> Dict:
        """
        Generate personalized outreach message for a lead.
        """
        try:
            # Gather lead context
            context = self._build_lead_context(lead)
            
            # Generate message based on channel
            if channel == 'email':
                return self._generate_email(context)
            elif channel == 'linkedin':
                return self._generate_linkedin_message(context)
            else:
                return self._generate_email(context)
                
        except Exception as e:
            print(f"Error generating outreach: {str(e)}")
            return {
                'subject': 'Re: Partnership Opportunity',
                'body': 'We would like to discuss potential collaboration opportunities.',
                'model': 'fallback',
                'error': str(e)
            }
    
    def _build_lead_context(self, lead) -> Dict:
        """Build context for outreach generation"""
        company = lead.company
        contact = lead.primary_contact
        
        # Get evidence
        evidence_list = []
        for evidence in company.evidence.all()[:5]:
            evidence_list.append({
                'type': evidence.evidence_type,
                'description': evidence.description
            })
        
        return {
            'company_name': company.name,
            'industry': company.industry,
            'description': company.description,
            'contact_name': contact.full_name if contact else '',
            'contact_title': contact.job_title if contact else '',
            'identified_problem': lead.identified_problem,
            'recommended_solution': lead.recommended_solution,
            'outreach_angle': lead.outreach_angle,
            'evidence': evidence_list,
            'score': lead.score
        }
    
    def _generate_email(self, context: Dict) -> Dict:
        """Generate email outreach"""
        prompt = f"""
Write a professional, personalized email outreach message for the following prospect:

Company: {context['company_name']}
Industry: {context['industry']}
Contact: {context['contact_name']} ({context['contact_title']})
Problem Identified: {context['identified_problem']}
Recommended Solution: {context['recommended_solution']}
Outreach Angle: {context['outreach_angle']}
Lead Score: {context['score']}/20

Key Evidence:
{self._format_evidence(context['evidence'])}

Requirements:
- Keep it under 200 words
- Focus on value and relevance
- Include a clear call-to-action
- Sound professional but not salesy
- Reference specific evidence when possible

Return ONLY a valid JSON response with:
{{
    "subject": "Email subject line",
    "body": "Email body content",
    "model": "model_used"
}}
"""
        return self._generate_with_ai(prompt, context, 'email')
    
    def _generate_linkedin_message(self, context: Dict) -> Dict:
        """Generate LinkedIn message"""
        prompt = f"""
Write a professional LinkedIn connection message or message for the following prospect:

Company: {context['company_name']}
Industry: {context['industry']}
Contact: {context['contact_name']} ({context['contact_title']})
Problem Identified: {context['identified_problem']}
Recommended Solution: {context['recommended_solution']}

Requirements:
- Keep it under 150 characters for connection request, 300 for message
- Focus on value and relevance
- Sound professional and authentic
- Include a clear call-to-action

Return ONLY a valid JSON response with:
{{
    "subject": "Message subject/preview",
    "body": "Message content",
    "model": "model_used"
}}
"""
        return self._generate_with_ai(prompt, context, 'linkedin')
    
    def _generate_with_ai(self, prompt: str, context: Dict, message_type: str) -> Dict:
        """Generate message using AI (Groq or OpenAI)"""
        try:
            if self.provider == 'groq':
                try:
                    from groq import Groq
                    client = Groq(api_key=self.api_key)
                except ImportError:
                    import openai
                    client = openai.OpenAI(
                        api_key=self.api_key,
                        base_url="https://api.groq.com/openai/v1"
                    )
            else:
                import openai
                client = openai.OpenAI(api_key=self.api_key)
            
            create_kwargs = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are an expert at writing professional business outreach messages. Respond ONLY with a valid JSON object."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "response_format": {"type": "json_object"}
            }
            
            # Retry loop for Groq rate limits (429)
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
            
            result = json.loads(response.choices[0].message.content)
            result['model'] = self.model
            return result
            
        except Exception as e:
            print(f"AI generation error ({self.provider}): {str(e)}")
            if message_type == 'email':
                return self._generate_fallback_email(context)
            else:
                return self._generate_fallback_linkedin(context)
    
    def _generate_fallback_email(self, context: Dict) -> Dict:
        """Generate fallback email without AI"""
        subject = f"Partnership opportunity with {context['company_name']}"
        
        body = f"""
Hi {context['contact_name'] or 'there'},

I noticed that {context['company_name']} is doing great work in the {context['industry']} space. Based on your focus on {context['identified_problem']}, I thought there might be an opportunity for us to explore how we could support your goals with {context['recommended_solution']}.

Would you be open to a brief 15-minute call to discuss this?

Best regards
"""
        
        return {
            'subject': subject,
            'body': body.strip(),
            'model': 'fallback'
        }
    
    def _generate_fallback_linkedin(self, context: Dict) -> Dict:
        """Generate fallback LinkedIn message without AI"""
        subject = f"Connection request - {context['company_name']}"
        
        body = f"""
Hi {context['contact_name'] or 'there'}, I've been following {context['company_name']}'s work in {context['industry']}. Would be great to connect and explore potential synergies around {context['recommended_solution']}.
"""
        
        return {
            'subject': subject,
            'body': body.strip(),
            'model': 'fallback'
        }
    
    def _format_evidence(self, evidence: list) -> str:
        """Format evidence for prompt"""
        if not evidence:
            return "No specific evidence available"
        
        formatted = []
        for item in evidence:
            formatted.append(f"- {item['type']}: {item['description']}")
        return '\n'.join(formatted)
