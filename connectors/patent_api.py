import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
import hashlib
from database import cache_api_response, get_cached_response
from .mock_data import MOCK_PATENTS

logger = logging.getLogger(__name__)

def search_patents(drug_name, indication):
    """
    Search patents using multiple sources with fallback to mock data
    """
    
    query_hash = hashlib.md5(f"patents-{drug_name}-{indication}".encode()).hexdigest()
    
    # Check cache first
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached patent data")
        return cached
    
    # Try live APIs first
    try:
        from .google_patents_api import search_google_patents
        from .uspto_api import search_uspto_patents
        from .free_patents_api import search_free_patents
        
        sources = [
            ("Google Patents", search_google_patents),
            ("USPTO", search_uspto_patents),
            ("Free Patents Online", search_free_patents),
        ]
        
        all_patents = []
        successful_sources = []
        
        for source_name, search_func in sources:
            try:
                logger.info(f"🔍 Trying {source_name}...")
                result = search_func(drug_name, indication)
                
                if result.get("patents") and len(result["patents"]) > 0:
                    logger.info(f"✅ {source_name}: Found {len(result['patents'])} patents")
                    all_patents.extend(result["patents"])
                    successful_sources.append(source_name)
                    
                    if len(all_patents) >= 10:
                        break
                        
            except Exception as e:
                logger.warning(f"⚠️ {source_name} failed: {str(e)}")
                continue
        
        if all_patents:
            # Remove duplicates
            unique_patents = []
            seen = set()
            for patent in all_patents:
                patent_id = patent.get("patent_number", "")
                if patent_id and patent_id not in seen:
                    seen.add(patent_id)
                    unique_patents.append(patent)
            
            result = {
                "total_patents": len(unique_patents),
                "patents": unique_patents[:10],
                "sources": successful_sources
            }
            
            cache_api_response(query_hash, "patents", result)
            return result
    
    except Exception as e:
        logger.warning(f"Patent API error: {str(e)}")
    
    # Fallback to mock data
    return _get_mock_patents(drug_name, indication)

def _get_mock_patents(drug_name, indication):
    """Return mock patent data"""
    logger.info(f"📋 Using mock patent data for {drug_name} + {indication}")
    
    drug_lower = drug_name.lower()
    indication_lower = indication.lower()
    
    if drug_lower in MOCK_PATENTS:
        if indication_lower in MOCK_PATENTS[drug_lower]:
            return MOCK_PATENTS[drug_lower][indication_lower]
    
    # Generic fallback
    return {
        "total_patents": 0,
        "patents": [],
        "note": "No mock data available"
    }