import time
import sys
import os
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_integrations import search_clinical_trials
from .base_agent import BaseAgent, AgentResponse
import logging

logger = logging.getLogger(__name__)

# ... rest of the file stays the same

class ClinicalTrialsAgent(BaseAgent):
    """Specialized agent for clinical trials research"""
    
    def __init__(self):
        super().__init__(
            name="Clinical Trials Agent",
            description="Searches and analyzes clinical trial data from ClinicalTrials.gov"
        )
    
    def execute(self, drug_name: str, indication: str) -> AgentResponse:
        """Search clinical trials and structure results"""
        
        start_time = time.time()
        errors = []
        
        try:
            logger.info(f"Searching clinical trials for {drug_name} + {indication}")
            
            # Fetch trials data
            trials_raw = search_clinical_trials(drug_name, indication)
            
            if "error" in trials_raw:
                errors.append(f"API Error: {trials_raw['error']}")
                return self._create_response(
                    status="error",
                    data=self._get_empty_structure(),
                    errors=errors,
                    execution_time_ms=time.time() - start_time
                )
            
            # Structure the response
            structured_data = self._structure_trials_data(trials_raw, drug_name, indication)
            
            execution_time = (time.time() - start_time) * 1000
            
            return self._create_response(
                status="success",
                data=structured_data,
                errors=errors if errors else None,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            logger.error(f"Clinical trials agent error: {str(e)}")
            errors.append(str(e))
            return self._create_response(
                status="error",
                data=self._get_empty_structure(),
                errors=errors,
                execution_time_ms=(time.time() - start_time) * 1000
            )
    
    def _structure_trials_data(self, raw_data: Dict, drug_name: str, indication: str) -> Dict[str, Any]:
        """Structure raw API data into meaningful format"""
        
        trials = raw_data.get("trials", [])
        
        # Analyze phase distribution
        phase_distribution = {}
        status_distribution = {}
        sponsor_types = {}
        
        for trial in trials:
            phase = trial.get("phase", "Unknown")
            status = trial.get("status", "Unknown")
            sponsor = trial.get("sponsor", "Unknown")
            
            phase_distribution[phase] = phase_distribution.get(phase, 0) + 1
            status_distribution[status] = status_distribution.get(status, 0) + 1
            sponsor_types[sponsor] = sponsor_types.get(sponsor, 0) + 1
        
        # Generate insights
        insights = self._generate_insights(trials, phase_distribution, status_distribution)
        
        return {
            "summary": {
                "drug": drug_name,
                "indication": indication,
                "total_trials": len(trials),
                "data_source": "ClinicalTrials.gov"
            },
            "distributions": {
                "by_phase": phase_distribution,
                "by_status": status_distribution,
                "by_sponsor": sponsor_types
            },
            "trials": trials,
            "insights": insights,
            "key_metrics": {
                "active_trials": sum(1 for t in trials if "Active" in t.get("status", "")),
                "recruiting_trials": sum(1 for t in trials if "Recruiting" in t.get("status", "")),
                "completed_trials": sum(1 for t in trials if "Completed" in t.get("status", ""))
            }
        }
    
    def _generate_insights(self, trials: list, phases: dict, statuses: dict) -> list:
        """Generate actionable insights from trial data"""
        
        insights = []
        
        total = len(trials)
        if total == 0:
            insights.append("❌ No clinical trials found for this drug-indication combination.")
            return insights
        
        insights.append(f"✅ Found {total} clinical trials matching the search criteria.")
        
        # Phase analysis
        if phases:
            max_phase = max(phases.items(), key=lambda x: x[1])
            insights.append(f"📊 Most trials ({max_phase[1]}) are in {max_phase[0]} phase.")
        
        # Status analysis
        recruiting = sum(1 for trial in trials if "Recruiting" in trial.get("status", ""))
        if recruiting > 0:
            insights.append(f"🔴 {recruiting} trials are currently recruiting patients.")
        
        completed = sum(1 for trial in trials if "Completed" in trial.get("status", ""))
        if completed > 0:
            insights.append(f"✅ {completed} trials have been completed (data may be available).")
        
        return insights
    
    def _get_empty_structure(self) -> Dict[str, Any]:
        """Return empty structure for error cases"""
        return {
            "summary": {"total_trials": 0},
            "distributions": {},
            "trials": [],
            "insights": [],
            "key_metrics": {}
        }