import requests
import hashlib
import logging
from database import cache_api_response, get_cached_response
from .mock_data import MOCK_CLINICAL_TRIALS

logger = logging.getLogger(__name__)

def search_clinical_trials(drug_name, indication):
    """Search ClinicalTrials.gov with mock fallback"""
    
    query_hash = hashlib.md5(f"trials-{drug_name}-{indication}".encode()).hexdigest()
    
    # Check cache first
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached clinical trials data")
        return cached
    
    try:
        logger.info(f"🔍 Searching ClinicalTrials.gov for {drug_name} + {indication}")
        
        url = "https://clinicaltrials.gov/api/v2/studies"
        params = {
            "query.cond": indication,
            "query.intr": drug_name,
            "pageSize": 50,
            "format": "json"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        studies = response.json().get("studies", [])
        
        trials = []
        for study in studies:
            try:
                protocol = study.get("protocolSection", {})
                id_module = protocol.get("identificationModule", {})
                status_module = protocol.get("statusModule", {})
                
                trial = {
                    "nct_id": id_module.get("nctId", "N/A"),
                    "title": id_module.get("officialTitle", "N/A"),
                    "status": status_module.get("overallStatus", "N/A"),
                    "phase": protocol.get("designModule", {}).get("phases", ["N/A"])[0],
                    "sponsor": protocol.get("sponsorsCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "N/A"),
                    "enrollment": protocol.get("designModule", {}).get("enrollmentInfo", {}).get("count", "N/A"),
                }
                trials.append(trial)
            except:
                continue
        
        result = {
            "total_trials": len(trials),
            "trials": trials[:10]
        }
        
        cache_api_response(query_hash, "clinicaltrials.gov", result)
        logger.info(f"✅ Found {len(trials)} clinical trials")
        
        return result
        
    except Exception as e:
        logger.warning(f"ClinicalTrials.gov API failed: {str(e)}")
        # Use mock data as fallback
        return _get_mock_trials(drug_name, indication)

def _get_mock_trials(drug_name, indication):
    """Return mock clinical trials data"""
    logger.info(f"📋 Using mock clinical trials data for {drug_name} + {indication}")
    
    drug_lower = drug_name.lower()
    indication_lower = indication.lower()
    
    if drug_lower in MOCK_CLINICAL_TRIALS:
        if indication_lower in MOCK_CLINICAL_TRIALS[drug_lower]:
            return MOCK_CLINICAL_TRIALS[drug_lower][indication_lower]
    
    # Generic fallback
    return {
        "total_trials": 0,
        "trials": [],
        "note": "No mock data available - check live API"
    }