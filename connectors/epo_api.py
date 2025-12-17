import requests
import logging
from database import cache_api_response, get_cached_response
import hashlib

logger = logging.getLogger(__name__)

def search_epo_patents(drug_name, indication):
    """Search European Patent Office database"""
    
    query_hash = hashlib.md5(f"epo-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached EPO data for {drug_name}")
        return cached
    
    try:
        logger.info(f"🔍 Searching EPO for {drug_name} + {indication}")
        
        # EPO Open Patent Services API
        url = "https://ops.espacenet.com/service/biblio"
        
        # Build CQL query
        query = f'(AP="{drug_name}" AND TI="{indication}") OR (TI="{drug_name} {indication}")'
        
        params = {
            "q": query,
            "Range": "1-20",
            "Format": "application/json"
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get("biblio-search", {}).get("hit", [])
            
            patents = []
            for result in results[:10]:
                try:
                    patent = {
                        "patent_number": result.get("document-id", {}).get("doc-number", "N/A"),
                        "title": result.get("bibliographic-data", {}).get("invention-title", "N/A"),
                        "filing_date": result.get("bibliographic-data", {}).get("filing-date", "N/A"),
                        "abstract": "",
                        "assignee": "European Patent Office",
                        "url": f"https://espacenet.com/patent/search?q={result.get('document-id', {}).get('doc-number', '')}"
                    }
                    patents.append(patent)
                except:
                    continue
            
            result = {
                "total_patents": len(patents),
                "patents": patents,
                "source": "European Patent Office"
            }
            
            cache_api_response(query_hash, "epo", result)
            logger.info(f"✅ Found {len(patents)} patents on EPO")
            return result
        else:
            return {
                "error": f"Status code: {response.status_code}",
                "total_patents": 0,
                "patents": []
            }
            
    except Exception as e:
        logger.warning(f"EPO error: {str(e)}")
        return {
            "error": str(e),
            "total_patents": 0,
            "patents": []
        }