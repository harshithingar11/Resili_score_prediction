"""
AI Report Generator
Uses Llama (via Ollama) to generate intelligent credit risk reports and insights
"""

import os
import logging
from typing import Dict, Any, List
from datetime import datetime
import json
import requests

logger = logging.getLogger(__name__)

class AIReportGenerator:
    def __init__(self):
        """Initialize the AI report generator with Llama via Ollama"""
        self.ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.model = os.getenv('OLLAMA_MODEL', 'llama3.2')  # Default to Llama 3.2
        self.available = False
        
        # Check if Ollama is running
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=2)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'] for m in models]
                logger.info(f"Ollama is running. Available models: {model_names}")
                
                # Check if our preferred model is available
                if any(self.model in name for name in model_names):
                    self.available = True
                    logger.info(f"Using Llama model: {self.model}")
                elif model_names:
                    # Use the first available model
                    self.model = model_names[0]
                    self.available = True
                    logger.info(f"Using available model: {self.model}")
                else:
                    logger.warning("No models found in Ollama. Please pull a model first.")
            else:
                logger.warning("Ollama API returned non-200 status")
        except requests.exceptions.RequestException as e:
            logger.warning(f"Ollama not available: {e}. Using fallback report generation.")
            logger.info("To enable AI reports, install Ollama from https://ollama.ai")
    
    def is_ready(self) -> bool:
        """Check if AI service is ready"""
        return self.available
    
    def generate_report(
        self,
        prediction_result: Dict[str, Any],
        customer_info: Dict[str, Any] = None,
        report_type: str = 'detailed'
    ) -> Dict[str, Any]:
        """
        Generate comprehensive credit risk report using AI
        
        Args:
            prediction_result: Prediction output from model
            customer_info: Additional customer context
            report_type: 'detailed' or 'summary'
        
        Returns:
            Dictionary containing the generated report
        """
        try:
            if not self.available:
                return self._generate_fallback_report(prediction_result, customer_info, report_type)
            
            # Prepare context for AI
            context = self._prepare_context(prediction_result, customer_info)
            
            # Generate appropriate prompt based on report type
            if report_type == 'summary':
                user_prompt = self._create_summary_prompt(context)
            else:
                user_prompt = self._create_detailed_prompt(context)
            
            # Create full prompt with system message
            full_prompt = """You are an expert credit risk analyst for ResiliScore, 
specializing in financial risk assessment and credit analysis. 
Provide professional, actionable insights based on ML predictions.

{user_prompt}"""
            
            full_prompt = full_prompt.format(user_prompt=user_prompt)
            
            # Call Ollama API
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 1500
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                report_content = response.json().get('response', '')
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return self._generate_fallback_report(prediction_result, customer_info, report_type)
            
            return {
                'report_type': report_type,
                'content': report_content,
                'generated_at': datetime.now().isoformat(),
                'model_used': self.model,
                'prediction_summary': {
                    'risk_level': prediction_result.get('risk_level', 'Unknown'),
                    'probability': prediction_result.get('probability', 0),
                    'confidence': prediction_result.get('confidence', 'Unknown')
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating AI report: {str(e)}")
            return self._generate_fallback_report(prediction_result, customer_info, report_type)
    
    def generate_insights(
        self,
        prediction_result: Dict[str, Any],
        analysis_type: str = 'risk_factors'
    ) -> Dict[str, Any]:
        """
        Generate AI-powered insights and recommendations
        
        Args:
            prediction_result: Prediction output from model
            analysis_type: Type of analysis ('risk_factors', 'recommendations', 'trends')
        
        Returns:
            Dictionary containing insights
        """
        try:
            if not self.available:
                return self._generate_fallback_insights(prediction_result, analysis_type)
            
            # Create analysis-specific prompt
            user_prompt = self._create_insights_prompt(prediction_result, analysis_type)
            
            # Create full prompt with system message
            full_prompt = f"""You are a credit risk analyst providing actionable insights. 
Be specific, data-driven, and focus on practical recommendations.

{user_prompt}"""
            
            # Call Ollama API
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 800
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                insights_content = response.json().get('response', '')
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return self._generate_fallback_insights(prediction_result, analysis_type)
            
            return {
                'analysis_type': analysis_type,
                'insights': insights_content,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return self._generate_fallback_insights(prediction_result, analysis_type)
    
    def _prepare_context(self, prediction_result: Dict, customer_info: Dict = None) -> Dict:
        """Prepare context information for AI prompts"""
        context = {
            'prediction': prediction_result.get('prediction', 0),
            'probability': prediction_result.get('probability', 0),
            'risk_level': prediction_result.get('risk_level', 'Unknown'),
            'confidence': prediction_result.get('confidence', 'Unknown'),
            'model_used': prediction_result.get('model_used', 'Unknown')
        }
        
        if customer_info:
            context['customer_info'] = customer_info
        
        return context
    
    def _create_detailed_prompt(self, context: Dict) -> str:
        """Create prompt for detailed report"""
        return f"""
Generate a comprehensive credit risk assessment report based on the following prediction:

**Prediction Results:**
- Risk Prediction: {context['prediction']} ({'Default Risk' if context['prediction'] == 1 else 'No Default Risk'})
- Default Probability: {context['probability']:.2%}
- Risk Level: {context['risk_level']}
- Model Confidence: {context['confidence']}
- Model Used: {context['model_used']}

Please provide a detailed report including:

1. **Executive Summary**: Brief overview of the risk assessment
2. **Risk Analysis**: Detailed interpretation of the probability score and risk level
3. **Key Risk Factors**: Potential factors contributing to this risk assessment
4. **Financial Health Indicators**: What this prediction suggests about financial stability
5. **Recommendations**: Actionable recommendations based on the risk level
6. **Mitigation Strategies**: If high risk, suggest risk mitigation approaches
7. **Monitoring Plan**: Suggested metrics and frequency for ongoing monitoring

Format the report professionally with clear sections and bullet points where appropriate.
"""
    
    def _create_summary_prompt(self, context: Dict) -> str:
        """Create prompt for summary report"""
        return f"""
Generate a concise credit risk summary based on the following prediction:

- Risk Prediction: {context['prediction']} ({'Default Risk' if context['prediction'] == 1 else 'No Default Risk'})
- Default Probability: {context['probability']:.2%}
- Risk Level: {context['risk_level']}
- Confidence: {context['confidence']}

Provide a brief summary (3-4 paragraphs) covering:
1. Overall risk assessment
2. Key implications
3. Primary recommendation

Keep it concise and actionable.
"""
    
    def _create_insights_prompt(self, prediction_result: Dict, analysis_type: str) -> str:
        """Create prompt for specific insights"""
        probability = prediction_result.get('probability', 0)
        risk_level = prediction_result.get('risk_level', 'Unknown')
        
        if analysis_type == 'risk_factors':
            return f"""
Based on a credit risk prediction with {probability:.2%} default probability ({risk_level} risk level),
identify and explain the top 5 potential risk factors that commonly contribute to this risk level.
Provide specific, actionable insights for each factor.
"""
        
        elif analysis_type == 'recommendations':
            return f"""
Based on a credit risk assessment showing {probability:.2%} default probability ({risk_level} risk level),
provide 5 specific, actionable recommendations for:
1. Risk mitigation strategies
2. Credit decision guidelines
3. Monitoring requirements
4. Portfolio management
5. Customer engagement approach
"""
        
        elif analysis_type == 'trends':
            return f"""
Based on a {risk_level} credit risk level with {probability:.2%} default probability,
analyze potential trends and patterns that might be relevant:
1. Market conditions impact
2. Portfolio implications
3. Early warning indicators
4. Seasonal factors
5. Economic sensitivity
"""
        
        else:
            return f"""
Provide general insights about a credit risk prediction showing 
{probability:.2%} default probability and {risk_level} risk level.
"""
    
    def _generate_fallback_report(
        self,
        prediction_result: Dict,
        customer_info: Dict,
        report_type: str
    ) -> Dict[str, Any]:
        """Generate a basic report when AI is not available"""
        
        probability = prediction_result.get('probability', 0)
        risk_level = prediction_result.get('risk_level', 'Unknown')
        prediction = prediction_result.get('prediction', 0)
        
        if report_type == 'summary':
            content = f"""
**Credit Risk Assessment Summary**

**Overall Assessment:** {risk_level} Risk
**Default Probability:** {probability:.2%}
**Prediction:** {'Default Risk Detected' if prediction == 1 else 'No Default Risk'}

**Key Findings:**
The predictive model has assessed this application with a {risk_level.lower()} risk level, 
indicating a {probability:.2%} probability of default within the next 2 years.

**Recommendation:**
{'Proceed with caution. Additional verification and risk mitigation measures recommended.' if prediction == 1 
 else 'Application shows acceptable risk profile for standard credit approval process.'}

**Next Steps:**
{'Enhanced monitoring and periodic review required.' if prediction == 1 
 else 'Standard monitoring protocols apply.'}
"""
        else:
            content = f"""
**Comprehensive Credit Risk Assessment Report**

**1. Executive Summary**
- Risk Level: {risk_level}
- Default Probability: {probability:.2%}
- Risk Classification: {'High Risk - Default Likely' if prediction == 1 else 'Low Risk - Default Unlikely'}

**2. Risk Analysis**
The ResiliScore predictive model has analyzed multiple financial indicators to assess credit risk. 
The calculated default probability of {probability:.2%} places this assessment in the {risk_level.lower()} risk category.

**3. Key Risk Indicators**
{'- Elevated default probability suggests financial stress factors may be present' if prediction == 1 
 else '- Low default probability indicates stable financial indicators'}
- Model confidence level: {prediction_result.get('confidence', 'Medium')}
- Assessment performed by: {prediction_result.get('model_used', 'Gradient Boosting')} model

**4. Recommendations**
{'- Consider additional verification of income sources' if prediction == 1 else '- Standard approval process recommended'}
{'- Implement enhanced monitoring protocols' if prediction == 1 else '- Apply regular monitoring schedule'}
{'- Consider higher interest rate or collateral requirements' if prediction == 1 else '- Standard terms and conditions apply'}

**5. Risk Mitigation**
{'- Shorter repayment periods may reduce exposure' if prediction == 1 else '- Standard risk management procedures'}
{'- Monthly financial review recommended' if prediction == 1 else '- Quarterly review cycle appropriate'}

**6. Monitoring Plan**
- Review frequency: {'Monthly' if prediction == 1 else 'Quarterly'}
- Key metrics to track: Payment history, utilization rates, delinquency indicators
- Alert thresholds: {'Immediate escalation on any missed payment' if prediction == 1 else 'Standard escalation procedures'}

**Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Model Version:** ResiliScore v1.0
"""
        
        return {
            'report_type': report_type,
            'content': content,
            'generated_at': datetime.now().isoformat(),
            'model_used': 'Fallback (AI not available)',
            'prediction_summary': {
                'risk_level': risk_level,
                'probability': probability,
                'confidence': prediction_result.get('confidence', 'Unknown')
            }
        }
    
    def _generate_fallback_insights(
        self,
        prediction_result: Dict,
        analysis_type: str
    ) -> Dict[str, Any]:
        """Generate basic insights when AI is not available"""
        
        probability = prediction_result.get('probability', 0)
        risk_level = prediction_result.get('risk_level', 'Unknown')
        
        insights_templates = {
            'risk_factors': f"""
**Top Risk Factors for {risk_level} Risk Level:**

1. **Payment History**: Historical delinquency patterns are strong predictors of future default
2. **Debt Utilization**: High credit utilization (>75%) indicates financial stress
3. **Income Stability**: Irregular income patterns increase default probability
4. **Number of Credit Lines**: Multiple recent credit inquiries suggest credit dependency
5. **Delinquency History**: Past 90+ day delinquencies significantly elevate risk
""",
            'recommendations': f"""
**Actionable Recommendations ({risk_level} Risk Level):**

1. **Credit Decision**: {'Decline or require additional collateral' if probability > 0.6 else 'Approve with standard or enhanced monitoring'}
2. **Pricing Strategy**: {'Risk-based pricing recommended' if probability > 0.5 else 'Standard pricing applicable'}
3. **Monitoring Frequency**: {'Monthly review required' if probability > 0.6 else 'Quarterly review sufficient'}
4. **Documentation**: {'Enhanced income verification needed' if probability > 0.5 else 'Standard documentation adequate'}
5. **Portfolio Action**: {'Flag for portfolio review' if probability > 0.6 else 'No special action required'}
""",
            'trends': f"""
**Risk Pattern Analysis:**

1. **Default Probability Segment**: Current assessment falls in {risk_level.lower()} risk category
2. **Portfolio Implications**: {probability:.1%} of similar profiles typically require enhanced monitoring
3. **Early Warning Signals**: Monitor for payment delays, credit line increases, utilization spikes
4. **Seasonal Considerations**: Risk levels may fluctuate with economic cycles
5. **Risk Trajectory**: {'Increasing risk - implement proactive measures' if probability > 0.6 else 'Stable risk profile'}
"""
        }
        
        content = insights_templates.get(analysis_type, "Insights not available for this analysis type.")
        
        return {
            'analysis_type': analysis_type,
            'insights': content,
            'generated_at': datetime.now().isoformat()
        }
