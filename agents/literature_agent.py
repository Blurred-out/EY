import time
from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from connectors import search_pubmed
from .base_agent import BaseAgent, AgentResponse
import logging

logger = logging.getLogger(__name__)

class LiteratureAgent(BaseAgent):
    """Specialized agent for scientific literature analysis"""
    
    def __init__(self):
        super().__init__(
            name="Literature Agent",
            description="Searches and analyzes scientific publications from PubMed"
        )
    
    def execute(self, drug_name: str, indication: str) -> AgentResponse:
        """Search scientific literature"""
        
        start_time = time.time()
        errors = []
        
        try:
            logger.info(f"Searching literature for {drug_name} + {indication}")
            
            # Fetch literature data
            papers_raw = search_pubmed(drug_name, indication)
            
            if "error" in papers_raw:
                errors.append(f"API Error: {papers_raw['error']}")
                return self._create_response(
                    status="error",
                    data=self._get_empty_structure(),
                    errors=errors,
                    execution_time_ms=(time.time() - start_time) * 1000
                )
            
            # Structure and analyze
            structured_data = self._structure_literature_data(papers_raw, drug_name, indication)
            
            execution_time = (time.time() - start_time) * 1000
            
            return self._create_response(
                status="success",
                data=structured_data,
                errors=errors if errors else None,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            logger.error(f"Literature agent error: {str(e)}")
            errors.append(str(e))
            return self._create_response(
                status="error",
                data=self._get_empty_structure(),
                errors=errors,
                execution_time_ms=(time.time() - start_time) * 1000
            )
    
    def _structure_literature_data(self, raw_data: Dict, drug_name: str, indication: str) -> Dict[str, Any]:
        """Structure literature data with analysis"""
        
        papers = raw_data.get("papers", [])
        
        # Categorize papers
        categorized = self._categorize_papers(papers)
        
        # Generate evidence summary
        evidence_summary = self._summarize_evidence(papers, drug_name, indication)
        
        # Extract key findings
        key_findings = self._extract_key_findings(papers)
        
        return {
            "summary": {
                "drug": drug_name,
                "indication": indication,
                "total_papers": len(papers),
                "data_source": "PubMed"
            },
            "categorization": categorized,
            "evidence_level": self._assess_evidence_level(papers),
            "key_findings": key_findings,
            "papers": papers,
            "research_gaps": self._identify_research_gaps(papers),
            "recommendations": self._generate_literature_recommendations(papers)
        }
    
    def _categorize_papers(self, papers: list) -> Dict[str, Any]:
        """Categorize papers by type"""
        
        categories = {
            "reviews": [],
            "clinical_trials": [],
            "observational": [],
            "mechanistic": [],
            "other": []
        }
        
        for paper in papers:
            title = paper.get("title", "").lower()
            
            if "review" in title or "systematic" in title or "meta" in title:
                categories["reviews"].append(paper)
            elif "trial" in title or "rct" in title:
                categories["clinical_trials"].append(paper)
            elif "observational" in title or "cohort" in title:
                categories["observational"].append(paper)
            elif "mechanism" in title or "pathway" in title:
                categories["mechanistic"].append(paper)
            else:
                categories["other"].append(paper)
        
        return {
            "review_articles": len(categories["reviews"]),
            "clinical_trials": len(categories["clinical_trials"]),
            "observational_studies": len(categories["observational"]),
            "mechanistic_studies": len(categories["mechanistic"])
        }
    
    def _summarize_evidence(self, papers: list, drug_name: str, indication: str) -> Dict[str, Any]:
        """Summarize evidence from papers"""
        
        if not papers:
            return {
                "summary": "No evidence found",
                "strength": "Insufficient data",
                "recommendation": "Conduct exploratory research"
            }
        
        total = len(papers)
        
        # Simple evidence strength assessment
        reviews = sum(1 for p in papers if "review" in p.get("title", "").lower())
        trials = sum(1 for p in papers if "trial" in p.get("title", "").lower())
        
        if total >= 20 and reviews >= 3:
            strength = "Strong"
        elif total >= 10 and trials >= 2:
            strength = "Moderate"
        elif total >= 5:
            strength = "Emerging"
        else:
            strength = "Limited"
        
        return {
            "summary": f"{total} publications found on {drug_name} for {indication}",
            "strength": strength,
            "publication_types": {
                "reviews": reviews,
                "clinical_trials": trials,
                "total": total
            }
        }
    
    def _assess_evidence_level(self, papers: list) -> Dict[str, Any]:
        """Assess quality of evidence"""
        
        total = len(papers)
        
        if total == 0:
            return {
                "level": "INSUFFICIENT",
                "quality": "Low",
                "strength": "No evidence available"
            }
        elif total < 5:
            return {
                "level": "LIMITED",
                "quality": "Low-Moderate",
                "strength": "Limited evidence base"
            }
        elif total < 15:
            return {
                "level": "MODERATE",
                "quality": "Moderate",
                "strength": "Reasonable evidence base"
            }
        else:
            return {
                "level": "SUBSTANTIAL",
                "quality": "High",
                "strength": "Strong evidence base"
            }
    
    def _extract_key_findings(self, papers: list) -> list:
        """Extract key findings from papers"""
        
        findings = []
        
        for paper in papers[:3]:  # Top 3 papers
            title = paper.get("title", "N/A")
            findings.append({
                "title": title,
                "journal": paper.get("journal", "N/A"),
                "year": paper.get("pub_date", "N/A")
            })
        
        return findings
    
    def _identify_research_gaps(self, papers: list) -> list:
        """Identify research gaps"""
        
        gaps = []
        
        if len(papers) < 5:
            gaps.append("Limited research on this drug-indication combination")
        
        gaps.append("Long-term efficacy and safety data needed")
        gaps.append("Head-to-head comparative studies recommended")
        
        return gaps
    
    def _generate_literature_recommendations(self, papers: list) -> list:
        """Generate recommendations based on literature"""
        
        recommendations = []
        
        if len(papers) == 0:
            recommendations.append("⚠️ No published evidence found - conduct initial feasibility studies")
        elif len(papers) < 5:
            recommendations.append("📚 Limited evidence base - additional studies recommended")
        elif len(papers) < 20:
            recommendations.append("✅ Moderate evidence base - proceed with caution")
        else:
            recommendations.append("✅ Strong evidence base - favorable for development")
        
        return recommendations
    
    def _get_empty_structure(self) -> Dict[str, Any]:
        """Return empty structure for error cases"""
        return {
            "summary": {"total_papers": 0},
            "categorization": {},
            "evidence_level": {},
            "key_findings": [],
            "papers": [],
            "research_gaps": [],
            "recommendations": []
        }