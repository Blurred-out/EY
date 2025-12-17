import requests
import json
import logging
from database import cache_api_response, get_cached_response
import hashlib

logger = logging.getLogger(__name__)

def search_uspto_patents(drug_name, indication):
    """Search USPTO using official API"""
    
    query_hash = hashlib.md5(f"uspto-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached USPTO data for {drug_name}")
        return cached
    
    try:
        logger.info(f"🔍 Searching USPTO for {drug_name} + {indication}")
        
        # USPTO Official API endpoint
        url = "https://developer.uspto.gov/api/v1/patent/search"
        
        # Build query
        query = f'(SPEC=("{drug_name}" OR TTL="{drug_name}")) AND (SPEC=("{indication}" OR TTL="{indication}"))'
        
        params = {
            "query": query,
            "fl": ["patentNumber", "title", "filingDate", "grantDate", "abstract", "assigneeEntity"],
            "rows": 20,
            "start": 0
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            patents_raw = data.get("patents", [])
            
            patents = []
            for patent in patents_raw[:10]:
                try:
                    patents.append({
                        "patent_number": patent.get("patentNumber", "N/A"),
                        "title": patent.get("title", "N/A"),
                        "filing_date": patent.get("filingDate", "N/A"),
                        "grant_date": patent.get("grantDate", "N/A"),
                        "abstract": patent.get("abstract", "N/A")[:200],
                        "assignee": patent.get("assigneeEntity", "N/A"),
                        "url": f"https://patents.uspto.gov/patent/{patent.get('patentNumber', '')}"
                    })
                except:
                    continue
            
            result = {
                "total_patents": len(patents),
                "patents": patents,
                "source": "USPTO Official"
            }
            
            cache_api_response(query_hash, "uspto", result)
            logger.info(f"✅ Found {len(patents)} patents on USPTO")
            return result
        else:
            return {
                "error": f"Status code: {response.status_code}",
                "total_patents": 0,
                "patents": []
            }
            
    except Exception as e:
        logger.warning(f"USPTO API error: {str(e)}")
        return {
            "error": str(e),
            "total_patents": 0,
            "patents": []
        }