import requests
from bs4 import BeautifulSoup
import re
import logging
from database import cache_api_response, get_cached_response
import hashlib

logger = logging.getLogger(__name__)

def search_google_patents(drug_name, indication):
    """Search Google Patents (Free, no API key needed)"""
    
    query_hash = hashlib.md5(f"google_patents-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached Google Patents data for {drug_name}")
        return cached
    
    try:
        logger.info(f"🔍 Searching Google Patents for {drug_name} + {indication}")
        
        # Build search URL
        search_query = f'("{drug_name}") AND ("{indication}" OR "therapy" OR "treatment")'
        url = "https://patents.google.com/api/gateway/v1/patents/search"
        
        params = {
            "query": search_query,
            "country": "US"
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            patents = data.get("results", [])
            
            structured_patents = []
            for patent in patents[:10]:
                try:
                    structured_patents.append({
                        "patent_number": patent.get("patentNumber", "N/A"),
                        "title": patent.get("title", "N/A"),
                        "filing_date": patent.get("filingDate", "N/A"),
                        "grant_date": patent.get("grantDate", "N/A"),
                        "abstract": patent.get("abstract", "N/A")[:200],
                        "assignee": patent.get("assigneeEntity", {}).get("displayName", "N/A"),
                        "url": f"https://patents.google.com/patent/{patent.get('patentNumber', '')}"
                    })
                except:
                    continue
            
            result = {
                "total_patents": len(structured_patents),
                "patents": structured_patents,
                "source": "Google Patents"
            }
            
            cache_api_response(query_hash, "google_patents", result)
            logger.info(f"✅ Found {len(structured_patents)} patents on Google Patents")
            return result
        else:
            raise Exception(f"Status code: {response.status_code}")
            
    except Exception as e:
        logger.warning(f"Google Patents API error: {str(e)}")
        # Fallback to simple web search
        return _search_patents_fallback(drug_name, indication)

def _search_patents_fallback(drug_name, indication):
    """Fallback: Return mock data with search instructions"""
    return {
        "total_patents": 0,
        "patents": [],
        "error": "API temporarily unavailable",
        "fallback_instructions": f"""
To search for patents manually:
1. Visit: https://patents.google.com
2. Search for: "{drug_name}" AND "{indication}"
3. Filter by:
   - Filing date (recent)
   - Patent status (active)
   - Assignee (companies, universities)
        """,
        "source": "Google Patents (Manual Search Required)"
    }