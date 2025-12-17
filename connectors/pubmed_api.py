import logging
from database import cache_api_response, get_cached_response
import hashlib
from .mock_data import MOCK_LITERATURE

logger = logging.getLogger(__name__)

def search_pubmed(drug_name, indication):
    """Search PubMed with mock fallback"""
    
    query_hash = hashlib.md5(f"pubmed-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        logger.info(f"✅ Using cached PubMed data")
        return cached
    
    try:
        logger.info(f"🔍 Searching PubMed for {drug_name} + {indication}")
        
        from Bio import Entrez
        Entrez.email = "researcher@pharma.com"
        
        # Search
        search_term = f"{drug_name} AND {indication}"
        handle = Entrez.esearch(db="pubmed", term=search_term, retmax=20)
        search_results = Entrez.read(handle)
        handle.close()
        
        pmids = search_results.get("IdList", [])[:10]
        
        papers = []
        for pmid in pmids:
            try:
                handle = Entrez.efetch(db="pubmed", id=pmid, rettype="xml")
                record = Entrez.read(handle)
                handle.close()
                
                article = record["PubmedArticle"][0]["MedlineCitation"]["Article"]
                
                paper = {
                    "pmid": pmid,
                    "title": article.get("ArticleTitle", "N/A"),
                    "journal": article.get("Journal", {}).get("Title", "N/A"),
                    "pub_date": article.get("ArticleDate", [{}])[0].get("Year", "N/A"),
                    "abstract": str(article.get("Abstract", {}).get("AbstractText", ["N/A"])[0])[:200]
                }
                papers.append(paper)
            except:
                continue
        
        result = {
            "total_papers": len(papers),
            "papers": papers
        }
        
        cache_api_response(query_hash, "pubmed", result)
        logger.info(f"✅ Found {len(papers)} PubMed papers")
        
        return result
        
    except Exception as e:
        logger.warning(f"PubMed API failed: {str(e)}")
        # Use mock data as fallback
        return _get_mock_literature(drug_name, indication)

def _get_mock_literature(drug_name, indication):
    """Return mock literature data"""
    logger.info(f"📋 Using mock PubMed data for {drug_name} + {indication}")
    
    drug_lower = drug_name.lower()
    indication_lower = indication.lower()
    
    if drug_lower in MOCK_LITERATURE:
        if indication_lower in MOCK_LITERATURE[drug_lower]:
            return MOCK_LITERATURE[drug_lower][indication_lower]
    
    # Generic fallback
    return {
        "total_papers": 0,
        "papers": [],
        "note": "No mock data available"
    }