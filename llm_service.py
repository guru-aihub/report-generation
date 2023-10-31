"""
LLM Service Module
Handles all interactions with OpenAI GPT models for generating defect descriptions
and executive summaries.
"""

import json
from typing import Dict, Any, Optional
from openai import OpenAI


class LLMService:
    """Service for interacting with OpenAI GPT models."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        """
        Initialize the LLM service.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI model to use (default: gpt-4o-mini)
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def generate_defect_description(self, defect_type: str, confidence: float,
                                    location: Optional[str] = None,
                                    severity: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate detailed description for a single defect using GPT.
        
        Args:
            defect_type: Type of defect
            confidence: Confidence score (0-1)
            location: Location of defect (optional)
            severity: Severity level (optional)
            
        Returns:
            Dictionary with enhanced defect information
        """
        prompt = self._build_defect_prompt(defect_type, confidence, location, severity)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert inspection engineer. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            result['defect_type'] = defect_type
            result['confidence_score'] = confidence
            result['location'] = location
            result['severity'] = severity
            
            return result
            
        except Exception as e:
            return self._get_fallback_defect_info(defect_type, confidence, location, severity, str(e))
    
    def generate_summary(self, defects: list[Dict[str, Any]]) -> str:
        """
        Generate executive summary of all defects using GPT.
        
        Args:
            defects: List of defect dictionaries
            
        Returns:
            Executive summary text
        """
        summary_data = self._prepare_summary_data(defects)
        prompt = self._build_summary_prompt(summary_data)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert technical writer specializing in inspection reports."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return self._get_fallback_summary(defects, str(e))
    
    def _build_defect_prompt(self, defect_type: str, confidence: float,
                            location: Optional[str], severity: Optional[str]) -> str:
        """Build the prompt for defect description generation."""
        location_text = f"\n- Location: {location}" if location else ""
        severity_text = f"\n- Severity: {severity}" if severity else ""
        
        return f"""You are an expert inspection engineer analyzing defect detection results.

Defect Information:
- Type: {defect_type}
- Confidence Score: {confidence:.2%}{location_text}{severity_text}

Please provide:
1. A detailed, professional description of this defect type
2. An assessment of the confidence level (high/medium/low based on the score)
3. Specific recommendations for addressing this defect
4. Potential impact if left unaddressed

Format your response as JSON with the following structure:
{{
    "description": "detailed description",
    "confidence_assessment": "high/medium/low",
    "recommendations": ["recommendation1", "recommendation2", ...],
    "impact": "potential impact description"
}}"""
    
    def _build_summary_prompt(self, summary_data: Dict[str, Any]) -> str:
        """Build the prompt for executive summary generation."""
        return f"""Generate an executive summary for an inspection report based on the following statistics:

{json.dumps(summary_data, indent=2)}

Provide a concise, professional executive summary (2-3 paragraphs) that:
1. Highlights the overall inspection findings
2. Summarizes the confidence levels of detections
3. Provides key insights and priorities
4. Mentions the most common defect types

Write in a professional, technical tone suitable for engineering reports."""
    
    def _prepare_summary_data(self, defects: list[Dict[str, Any]]) -> Dict[str, Any]:
        """Prepare summary statistics from defects list."""
        total_defects = len(defects)
        high_confidence = sum(1 for d in defects if d.get('confidence_score', 0) >= 0.8)
        medium_confidence = sum(1 for d in defects if 0.5 <= d.get('confidence_score', 0) < 0.8)
        low_confidence = sum(1 for d in defects if d.get('confidence_score', 0) < 0.5)
        
        defect_types = {}
        for defect in defects:
            defect_type = defect.get('defect_type', 'Unknown')
            defect_types[defect_type] = defect_types.get(defect_type, 0) + 1
        
        return {
            "total_defects": total_defects,
            "high_confidence_count": high_confidence,
            "medium_confidence_count": medium_confidence,
            "low_confidence_count": low_confidence,
            "defect_type_distribution": defect_types
        }
    
    def _get_fallback_defect_info(self, defect_type: str, confidence: float,
                                  location: Optional[str], severity: Optional[str],
                                  error_msg: str) -> Dict[str, Any]:
        """Return fallback defect information when API call fails."""
        print(f"Error generating description for {defect_type}: {error_msg}")
        return {
            "defect_type": defect_type,
            "description": f"Defect detected: {defect_type}",
            "confidence_assessment": "medium",
            "recommendations": ["Review defect manually", "Consult with inspection team"],
            "impact": "Requires further investigation",
            "confidence_score": confidence,
            "location": location,
            "severity": severity
        }
    
    def _get_fallback_summary(self, defects: list[Dict[str, Any]], error_msg: str) -> str:
        """Return fallback summary when API call fails."""
        print(f"Error generating summary: {error_msg}")
        
        total_defects = len(defects)
        high_confidence = sum(1 for d in defects if d.get('confidence_score', 0) >= 0.8)
        medium_confidence = sum(1 for d in defects if 0.5 <= d.get('confidence_score', 0) < 0.8)
        low_confidence = sum(1 for d in defects if d.get('confidence_score', 0) < 0.5)
        
        defect_types = {}
        for defect in defects:
            defect_type = defect.get('defect_type', 'Unknown')
            defect_types[defect_type] = defect_types.get(defect_type, 0) + 1
        
        common_types = ', '.join(list(defect_types.keys())[:3])
        
        return f"""Executive Summary:
This inspection identified {total_defects} potential defects across the inspected area. 
{high_confidence} defects were detected with high confidence (≥80%), {medium_confidence} with medium confidence (50-79%), 
and {low_confidence} with low confidence (<50%). The most common defect types include: {common_types}.
Further investigation and remediation are recommended for high-confidence detections."""




