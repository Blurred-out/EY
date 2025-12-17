import time
from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from connectors import search_patents
from .base_agent import BaseAgent, AgentResponse
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class PatentAgent(BaseAgent):
    """Specialized agent for patent landscape analysis"""
    
    def __init__(self):
        super().__init__(
            name="Patent Agent",
            description="Analyzes patent landscapes and freedom-to-operate"
        )
    
    def execute(self, drug_name: str, indication: str) -> AgentResponse:
        """Analyze patent landscape"""
        
        start_time = time.time()
        errors = []
        
        try:
            logger.info(f"Analyzing patents for {drug_name} + {indication}")
            
            # Fetch patent data
            patents_raw = search_patents(drug_name, indication)
            
            if "error" in patents_raw:
                logger.warning(f"Patent API error: {patents_raw['error']}")
                errors.append(f"API Error: {patents_raw['error']}")
                # Return partial data instead of full error
                return self._create_response(
                    status="partial",  # Changed from "error" to "partial"
                    data=self._get_fallback_structure(drug_name, indication),
                    errors=errors,
                    execution_time_ms=(time.time() - start_time) * 1000
                )
            
            # Structure and analyze
            structured_data = self._structure_patent_data(patents_raw, drug_name, indication)
            
            execution_time = (time.time() - start_time) * 1000
            
            return self._create_response(
                status="success",
                data=structured_data,
                errors=errors if errors else None,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            logger.error(f"Patent agent error: {str(e)}")
            errors.append(str(e))
            return self._create_response(
                status="partial",
                data=self._get_fallback_structure(drug_name, indication),
                errors=errors,
                execution_time_ms=(time.time() - start_time) * 1000
            )
    
    def _structure_patent_data(self, raw_data: Dict, drug_name: str, indication: str) -> Dict[str, Any]:
        """Structure patent data with FTO analysis"""
        
        patents = raw_data.get("patents", [])
        
        # FTO Assessment
        fto_assessment = self._assess_freedom_to_operate(patents)
        
        # Risk analysis
        risk_analysis = self._analyze_risks(patents)
        
        # Opportunity analysis
        opportunities = self._identify_opportunities(patents)
        
        return {
            "summary": {
                "drug": drug_name,
                "indication": indication,
                "total_patents": len(patents),
                "data_source": "USPTO PatentsView"
            },
            "freedom_to_operate": fto_assessment,
            "risk_analysis": risk_analysis,
            "opportunities": opportunities,
            "patents": patents,
            "recommendations": self._generate_recommendations(fto_assessment, opportunities)
        }
    
    def _assess_freedom_to_operate(self, patents: list) -> Dict[str, Any]:
        """Assess freedom to operate"""
        
        if not patents:
            return {
                "overall_risk": "LOW",
                "blocking_patents": 0,
                "assessment": "✅ No patent obstacles identified."
            }
        
        # Simple risk scoring based on patent count
        patent_count = len(patents)
        
        if patent_count > 5:
            risk = "HIGH"
            explanation = f"⚠️ {patent_count} patents found - detailed FTO analysis recommended"
        elif patent_count > 2:
            risk = "MEDIUM"
            explanation = f"⚡ {patent_count} patents found - manageable with proper strategy"
        else:
            risk = "LOW"
            explanation = f"✅ {patent_count} patents found - minimal obstacles"
        
        return {
            "overall_risk": risk,
            "blocking_patents": patent_count,
            "assessment": explanation
        }
    
    def _analyze_risks(self, patents: list) -> Dict[str, Any]:
        """Analyze specific risks"""
        
        return {
            "patent_clustering": len(patents) > 3,
            "recent_filings": any(self._is_recent(p.get("filing_date", "")) for p in patents),
            "potential_conflicts": len(patents),
            "recommendations": self._get_risk_recommendations(patents)
        }
    
    def _identify_opportunities(self, patents: list) -> Dict[str, Any]:
        """Identify licensing/workaround opportunities"""
        
        opportunities = {
            "licensing_candidates": [],
            "expiring_soon": [],
            "design_around_possible": len(patents) < 5
        }
        
        return opportunities
    
    def _is_recent(self, date_str: str) -> bool:
        """Check if patent is from last 2 years"""
        try:
            # Simple year extraction
            year = int(date_str[-4:]) if len(date_str) >= 4 else 0
            current_year = datetime.now().year
            return current_year - year <= 2
        except:
            return False
    
    def _generate_recommendations(self, fto: Dict, opportunities: Dict) -> list:
        """Generate strategic recommendations"""
        
        recommendations = []
        
        if fto["overall_risk"] == "HIGH":
            recommendations.append("🔴 Conduct detailed freedom-to-operate analysis with IP counsel")
            recommendations.append("🔴 Explore patent licensing opportunities")
        elif fto["overall_risk"] == "MEDIUM":
            recommendations.append("⚡ Consider alternative formulation strategies")
            recommendations.append("⚡ Evaluate licensing vs. development costs")
        else:
            recommendations.append("✅ Favorable IP landscape - proceed with development")
        
        if opportunities["design_around_possible"]:
            recommendations.append("💡 Design-around opportunities may be available")
        
        return recommendations
    
    def _get_risk_recommendations(self, patents: list) -> list:
        """Get risk-specific recommendations"""
        return []
    
    def _get_empty_structure(self) -> Dict[str, Any]:
        """Return empty structure for error cases"""
        return {
            "summary": {"total_patents": 0},
            "freedom_to_operate": {},
            "risk_analysis": {},
            "opportunities": {},
            "patents": [],
            "recommendations": []
        }
    
    def _get_fallback_structure(self, drug_name: str, indication: str) -> Dict[str, Any]:
        """Return fallback structure when API fails"""
        return {
            "summary": {
                "drug": drug_name,
                "indication": indication,
                "total_patents": 0,
                "data_source": "USPTO PatentsView (Limited)"
            },
            "freedom_to_operate": {
                "overall_risk": "UNKNOWN",
                "blocking_patents": 0,
                "assessment": "⚠️ Patent data unavailable. Please check with USPTO directly."
            },
            "risk_analysis": {
                "patent_clustering": False,
                "recent_filings": False,
                "potential_conflicts": 0
            },
            "opportunities": {
                "licensing_candidates": [],
                "expiring_soon": [],
                "design_around_possible": True
            },
            "patents": [],
            "recommendations": [
                "📋 Conduct manual USPTO search for comprehensive patent review",
                "🔗 Visit: https://www.uspto.gov/ for direct access",
                "📞 Consider consulting with a patent attorney"
            ]
        }