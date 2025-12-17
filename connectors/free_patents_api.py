import requests
import logging
from database import cache_api_response, get_cached_response
import hashlib
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

def search_free_patents(drug_name, indication):
    """Search FreePatentsOnline.com"""
    
    query_hash = hashlib.md5(f"freepatents-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached FreePatents data for {drug_name}")
        return cached
    
    try:
        logger.info(f"🔍 Searching FreePatentsOnline for {drug_name} + {indication}")
        
        url = "https://www.freepatentsonline.com/cgi-bin/Abstract.html"
        
        params = {
            "term": f'("{drug_name}" AND ("{indication}" OR "therapy"))',
            "sort": "date"
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            patents = []
            
            # Parse results from HTML
            results = soup.find_all('tr', class_='txt12')
            
            for result in results[:10]:
                try:
                    cells = result.find_all('td')
                    if len(cells) >= 4:
                        patent = {
                            "patent_number": cells[0].text.strip(),
                            "title": cells[1].text.strip(),
                            "filing_date": cells[2].text.strip(),
                            "assignee": cells[3].text.strip() if len(cells) > 3 else "N/A",
                            "abstract": "",
                            "url": cells[0].find('a')['href'] if cells[0].find('a') else ""
                        }
                        patents.append(patent)
                except:
                    continue
            
            result = {
                "total_patents": len(patents),
                "patents": patents,
                "source": "FreePatentsOnline"
            }
            
            cache_api_response(query_hash, "freepatents", result)
            logger.info(f"✅ Found {len(patents)} patents on FreePatentsOnline")
            return result
        else:
            return {
                "error": f"Status code: {response.status_code}",
                "total_patents": 0,
                "patents": []
            }
            
    except Exception as e:
        logger.warning(f"FreePatents error: {str(e)}")
        return {
            "error": str(e),
            "total_patents": 0,
            "patents": []
        }