import requests
import hashlib
from database import cache_api_response, get_cached_response

# ==================== CLINICAL TRIALS ====================
def search_clinical_trials(drug_name, indication):
    """Search ClinicalTrials.gov (FREE)"""
    
    query_hash = hashlib.md5(f"trials-{drug_name}-{indication}".encode()).hexdigest()
    
    # Check cache first
    cached = get_cached_response(query_hash)
    if cached:
        return cached
    
    try:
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
            "trials": trials[:10]  # Top 10
        }
        
        # Cache result
        cache_api_response(query_hash, "clinicaltrials.gov", result)
        
        return result
        
    except Exception as e:
        return {"error": str(e), "total_trials": 0, "trials": []}

# ==================== PATENTS ====================
def search_patents(drug_name, indication):
    """Search USPTO PatentsView API (FREE)"""
    
    query_hash = hashlib.md5(f"patents-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        return cached
    
    try:
        query = {
            "q": f'"{drug_name}" AND ({indication} OR cognitive OR brain)',
            "f": ["patent_number", "patent_title", "patent_date", "patent_abstract"],
            "o": {"page": 1, "per_page": 10}
        }
        
        url = "https://api.patentsview.org/patents/query"
        response = requests.post(url, json=query, timeout=10)
        response.raise_for_status()
        
        patents_raw = response.json().get("patents", [])
        
        patents = []
        for patent in patents_raw:
            try:
                p = {
                    "patent_number": patent.get("patent_number", "N/A"),
                    "title": patent.get("patent_title", "N/A"),
                    "filing_date": patent.get("patent_date", "N/A"),
                    "abstract": patent.get("patent_abstract", "N/A")[:200]  # First 200 chars
                }
                patents.append(p)
            except:
                continue
        
        result = {
            "total_patents": len(patents),
            "patents": patents[:10]
        }
        
        cache_api_response(query_hash, "patents", result)
        
        return result
        
    except Exception as e:
        return {"error": str(e), "total_patents": 0, "patents": []}

# ==================== PUBMED LITERATURE ====================
def search_pubmed(drug_name, indication):
    """Search PubMed for scientific papers (FREE)"""
    
    query_hash = hashlib.md5(f"pubmed-{drug_name}-{indication}".encode()).hexdigest()
    
    cached = get_cached_response(query_hash)
    if cached:
        return cached
    
    try:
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
                    "abstract": article.get("Abstract", {}).get("AbstractText", ["N/A"])[0][:200]
                }
                papers.append(paper)
            except:
                continue
        
        result = {
            "total_papers": len(papers),
            "papers": papers
        }
        
        cache_api_response(query_hash, "pubmed", result)
        
        return result
        
    except Exception as e:
        return {"error": str(e), "total_papers": 0, "papers": []}