import time
import logging
import google.generativeai as genai
import os
import json
from typing import Dict, Any
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from agents import ClinicalTrialsAgent, PatentAgent, LiteratureAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class PharmacaResearchAgent:
    """Master orchestrator for pharmaceutical research"""
    
    def __init__(self):
        """Initialize master agent and worker agents"""
        
        # Initialize specialized agents
        self.clinical_agent = ClinicalTrialsAgent()
        self.patent_agent = PatentAgent()
        self.literature_agent = LiteratureAgent()
        
        # Configure Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        logger.info("✅ Master Agent initialized with 3 specialized workers")
    
    def research(self, drug_name: str, indication: str) -> Dict[str, Any]:
        """Execute comprehensive research workflow"""
        
        start_time = time.time()
        logger.info(f"🚀 Starting research: {drug_name} for {indication}")
        
        # Execute all agents in parallel
        print("\n" + "="*60)
        print("🔍 EXECUTING SPECIALIZED AGENTS (PARALLEL)")
        print("="*60)
        agent_results = self._execute_agents_parallel(drug_name, indication)
        
        # Synthesize with AI
        print("\n" + "="*60)
        print("🤖 AI SYNTHESIS & ANALYSIS")
        print("="*60)
        ai_synthesis = self._synthesize_with_ai(drug_name, indication, agent_results)
        
        # Compile final report
        execution_time = time.time() - start_time
        final_report = self._compile_final_report(
            drug_name,
            indication,
            agent_results,
            ai_synthesis,
            execution_time
        )
        
        logger.info(f"✅ Research completed in {execution_time:.2f}s")
        print("\n" + "="*60)
        print(f"✅ RESEARCH COMPLETE ({execution_time:.2f}s)")
        print("="*60 + "\n")
        
        return final_report
    
    def _execute_agents_parallel(self, drug_name: str, indication: str) -> Dict:
        """Execute all agents in parallel for speed"""
        
        results = {}
        
        with ThreadPoolExecutor(max_workers=3) as executor:
            # Submit all tasks
            futures = {
                "clinical_trials": executor.submit(
                    self.clinical_agent.execute,
                    drug_name=drug_name,
                    indication=indication
                ),
                "patents": executor.submit(
                    self.patent_agent.execute,
                    drug_name=drug_name,
                    indication=indication
                ),
                "literature": executor.submit(
                    self.literature_agent.execute,
                    drug_name=drug_name,
                    indication=indication
                )
            }
            
            # Collect results as they complete
            for agent_name, future in futures.items():
                try:
                    result = future.result(timeout=30)
                    results[agent_name] = result
                    status_icon = "✅" if result.status == "success" else "⚠️"
                    print(f"{status_icon} {agent_name}: {result.status} ({result.execution_time_ms:.0f}ms)")
                except Exception as e:
                    logger.error(f"❌ Error in {agent_name}: {str(e)}")
                    results[agent_name] = None
                    print(f"❌ {agent_name}: ERROR")
        
        return results
    
    def _synthesize_with_ai(self, 
                           drug_name: str, 
                           indication: str, 
                           agent_results: Dict) -> Dict[str, Any]:
        """Use Gemini to synthesize results"""
        
        try:
            # Prepare context for AI
            context = self._prepare_synthesis_context(drug_name, indication, agent_results)
            
            # Create comprehensive prompt
            prompt = f"""
You are a pharmaceutical research expert with 15+ years of experience. Analyze this comprehensive research data for drug repurposing opportunities.

RESEARCH QUERY: {drug_name} for {indication}

DATA FROM SPECIALIZED AGENTS:
{json.dumps(context, indent=2, default=str)[:3000]}  # Limit context to 3000 chars

Based on this data, provide a VALID JSON response (ONLY JSON, NO markdown) with these exact fields:

{{
  "overall_opportunity_score": <number 0-100>,
  "clinical_verdict": "<GO|NO-GO|FURTHER_STUDY>",
  "patent_verdict": "<GO|NO-GO|CAUTION>",
  "scientific_evidence": "<2-3 sentence summary of scientific support>",
  "top_3_risks": [<3 specific risks>],
  "top_3_opportunities": [<3 specific opportunities>],
  "investment_potential": "<Brief assessment of commercial viability>",
  "next_steps": [<3-4 actionable recommendations>],
  "timeline_estimate": <number in months>,
  "confidence_level": "<low|medium|high>",
  "executive_summary": "<1 paragraph summary>"
}}

CRITICAL: Return ONLY valid JSON, starting with {{ and ending with }}
"""
            
            response = self.model.generate_content(prompt)
            
            # Extract and parse JSON
            try:
                import re
                # Find JSON object
                json_match = re.search(r'\{[\s\S]*\}', response.text)
                if json_match:
                    synthesis = json.loads(json_match.group())
                    print("✅ AI synthesis successful")
                else:
                    raise ValueError("No JSON found in response")
            except json.JSONDecodeError:
                logger.warning("Failed to parse AI response as JSON")
                synthesis = self._get_default_synthesis(response.text)
            
            return synthesis
            
        except Exception as e:
            logger.error(f"❌ Synthesis error: {str(e)}")
            print(f"❌ AI synthesis error: {str(e)}")
            return self._get_default_synthesis("")
    
    def _prepare_synthesis_context(self, 
                                   drug_name: str, 
                                   indication: str,
                                   agent_results: Dict) -> Dict:
        """Prepare clean context for AI synthesis"""
        
        context = {
            "drug": drug_name,
            "indication": indication,
            "agents": {}
        }
        
        for agent_name, response in agent_results.items():
            if response:
                context["agents"][agent_name] = response.to_dict()
        
        return context
    
    def _get_default_synthesis(self, response_text: str) -> Dict:
        """Return default synthesis structure"""
        return {
            "overall_opportunity_score": 50,
            "clinical_verdict": "FURTHER_STUDY",
            "patent_verdict": "CAUTION",
            "scientific_evidence": "Analysis in progress. Please review individual agent reports.",
            "top_3_risks": ["Limited data available", "Further validation needed", "Market assessment pending"],
            "top_3_opportunities": ["Potential clinical value", "Patent landscape under review", "Literature review ongoing"],
            "investment_potential": "Moderate - requires additional analysis",
            "next_steps": ["Conduct detailed FTO analysis", "Review latest clinical trial data", "Consult with regulatory experts"],
            "timeline_estimate": 12,
            "confidence_level": "medium",
            "executive_summary": response_text or "Analysis complete. Review detailed sections for insights."
        }
    
    def _compile_final_report(self, 
                            drug_name: str, 
                            indication: str,
                            agent_results: Dict,
                            ai_synthesis: Dict,
                            execution_time: float) -> Dict[str, Any]:
        """Compile final comprehensive report"""
        
        # Build agent metadata safely
        agent_metadata = {}
        for agent_name, response in agent_results.items():
            if response:
                try:
                    # Use format_metrics() method which now exists on AgentResponse
                    agent_metadata[agent_name] = response.format_metrics()
                except Exception as e:
                    logger.error(f"Error formatting metrics for {agent_name}: {str(e)}")
                    agent_metadata[agent_name] = {
                        "agent": agent_name,
                        "status": response.status if response else "unknown",
                        "error": str(e)
                    }
        
        return {
            "metadata": {
                "drug": drug_name,
                "indication": indication,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "execution_time_seconds": execution_time,
                "system_version": "1.0.0"
            },
            "clinical_trials": agent_results.get("clinical_trials").to_dict() 
                            if agent_results.get("clinical_trials") else {},
            "patents": agent_results.get("patents").to_dict() 
                    if agent_results.get("patents") else {},
            "literature": agent_results.get("literature").to_dict() 
                        if agent_results.get("literature") else {},
            "ai_synthesis": ai_synthesis,
            "agent_metadata": agent_metadata
        }
    
    def generate_summary(self, report: dict) -> str:
        """Generate executive summary from report"""
        
        synthesis = report.get("ai_synthesis", {})
        return synthesis.get("executive_summary", "Summary not available")