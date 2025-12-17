import asyncio
import time
import logging
from typing import Dict, Any
from concurrent.futures import ThreadPoolExecutor
import google.generativeai as genai
from .clinical_trials_agent import ClinicalTrialsAgent
from .patent_agent import PatentAgent
from .literature_agent import LiteratureAgent
from .base_agent import AgentResponse
import json
import os

logger = logging.getLogger(__name__)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class MasterAgent:
    """Orchestrator for all specialized agents"""
    
    def __init__(self, gemini_api_key: str):
        self.clinical_agent = ClinicalTrialsAgent()
        self.patent_agent = PatentAgent()
        self.literature_agent = LiteratureAgent()
        
        # Configure Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        self.execution_log = []
    
    def research(self, drug_name: str, indication: str) -> Dict[str, Any]:
        """Execute full research workflow with all agents"""
        
        start_time = time.time()
        logger.info(f"🚀 Starting comprehensive research: {drug_name} for {indication}")
        
        # Execute all agents in parallel
        print("🔍 Executing specialized agents...")
        agent_results = self._execute_agents_parallel(drug_name, indication)
        
        # Synthesize with AI
        print("🤖 Synthesizing analysis with Gemini...")
        ai_synthesis = self._synthesize_with_ai(drug_name, indication, agent_results)
        
        # Compile final report
        final_report = self._compile_final_report(
            drug_name,
            indication,
            agent_results,
            ai_synthesis,
            start_time
        )
        
        logger.info(f"✅ Research completed in {time.time() - start_time:.2f}s")
        
        return final_report
    
    def _execute_agents_parallel(self, drug_name: str, indication: str) -> Dict[str, AgentResponse]:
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
                    results[agent_name] = future.result(timeout=30)
                    print(f"✅ {agent_name}: Complete")
                except Exception as e:
                    logger.error(f"Error in {agent_name}: {str(e)}")
                    results[agent_name] = AgentResponse(
                        agent_name=agent_name,
                        status="error",
                        data={},
                        errors=[str(e)]
                    )
        
        return results
    
    def _synthesize_with_ai(self, 
                        drug_name: str, 
                        indication: str, 
                        agent_results: Dict) -> Dict[str, Any]:
        """Use Gemini to synthesize results with fallback"""
        
        try:
            if not self.model:
                raise Exception("Gemini model not available")
            
            # ... existing AI synthesis code ...
            
        except Exception as e:
            logger.warning(f"⚠️ AI synthesis failed: {str(e)}")
            print(f"⚠️ Using fallback synthesis (Gemini unavailable)")
            return self._get_fallback_synthesis(drug_name, indication, agent_results)

    def _get_fallback_synthesis(self, drug_name: str, indication: str, agent_results: Dict) -> Dict:
        """Fallback synthesis when AI is unavailable"""
        
        # Analyze available data
        trials_data = agent_results.get("clinical_trials", {})
        patent_data = agent_results.get("patents", {})
        lit_data = agent_results.get("literature", {})
        
        trials_count = trials_data.data.get("summary", {}).get("total_trials", 0) if trials_data and hasattr(trials_data, 'data') else 0
        patents_count = patent_data.data.get("summary", {}).get("total_patents", 0) if patent_data and hasattr(patent_data, 'data') else 0
        papers_count = lit_data.data.get("summary", {}).get("total_papers", 0) if lit_data and hasattr(lit_data, 'data') else 0
        
        # Calculate opportunity score based on available data
        score = 0
        if trials_count > 0:
            score += 30
        if papers_count > 3:
            score += 30
        if patents_count < 3:
            score += 20
        
        # Determine verdict
        if score > 60:
            clinical_verdict = "GO"
        elif score > 40:
            clinical_verdict = "FURTHER_STUDY"
        else:
            clinical_verdict = "NO-GO"
        
        return {
            "overall_opportunity_score": score,
            "clinical_verdict": clinical_verdict,
            "patent_verdict": "CAUTION" if patents_count > 0 else "GO",
            "scientific_evidence": f"Analysis based on {papers_count} publications found. Limited AI analysis available.",
            "top_3_risks": [
                "Limited data for comprehensive assessment",
                "Requires additional clinical validation",
                "Market potential needs verification"
            ],
            "top_3_opportunities": [
                f"Found {trials_count} relevant clinical trials",
                f"Located {papers_count} scientific publications",
                "Potential for novel application"
            ],
            "investment_potential": "Moderate - requires additional analysis",
            "next_steps": [
                "Conduct detailed literature review",
                "Assess clinical trial outcomes",
                "Perform comprehensive IP analysis"
            ],
            "timeline_estimate": 12,
            "confidence_level": "medium",
            "executive_summary": f"Analysis of {drug_name} for {indication} shows moderate potential. {trials_count} trials found, {papers_count} publications reviewed."
        }
    
    def _prepare_synthesis_context(self, 
                                   drug_name: str, 
                                   indication: str,
                                   agent_results: Dict[str, AgentResponse]) -> Dict:
        """Prepare clean context for AI synthesis"""
        
        context = {
            "drug": drug_name,
            "indication": indication,
            "agents": {}
        }
        
        for agent_name, response in agent_results.items():
            context["agents"][agent_name] = response.to_dict()
        
        return context
    
    def _compile_final_report(self, 
                             drug_name: str, 
                             indication: str,
                             agent_results: Dict[str, AgentResponse],
                             ai_synthesis: Dict,
                             start_time: float) -> Dict[str, Any]:
        """Compile final comprehensive report"""
        
        return {
            "metadata": {
                "drug": drug_name,
                "indication": indication,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "execution_time_seconds": time.time() - start_time
            },
            "clinical_trials": agent_results.get("clinical_trials").to_dict() 
                              if agent_results.get("clinical_trials") else {},
            "patents": agent_results.get("patents").to_dict() 
                      if agent_results.get("patents") else {},
            "literature": agent_results.get("literature").to_dict() 
                         if agent_results.get("literature") else {},
            "ai_synthesis": ai_synthesis,
            "agent_metadata": {
                agent_name: response.format_metrics() 
                for agent_name, response in agent_results.items()
            }
        }