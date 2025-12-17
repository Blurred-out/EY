from .clinical_trials_api import search_clinical_trials
from .pubmed_api import search_pubmed
from .google_patents_api import search_google_patents
from .uspto_api import search_uspto_patents
from .free_patents_api import search_free_patents

def search_patents(drug_name, indication):
    """
    Search patents using multiple sources with fallback
    Tries each source and returns the best result
    """
    
    import logging
    logger = logging.getLogger(__name__)
    
    sources = [
        ("Google Patents", search_google_patents),
        ("USPTO", search_uspto_patents),
        ("Free Patents Online", search_free_patents),
    ]
    
    all_patents = []
    
    for source_name, search_func in sources:
        try:
            logger.info(f"Trying {source_name}...")
            result = search_func(drug_name, indication)
            
            if result.get("patents") and len(result["patents"]) > 0:
                logger.info(f"✅ {source_name}: Found {len(result['patents'])} patents")
                all_patents.extend(result["patents"])
                
                # Return if we have good results
                if len(all_patents) >= 5:
                    break
            else:
                logger.warning(f"⚠️ {source_name}: No patents found")
                
        except Exception as e:
            logger.warning(f"⚠️ {source_name} failed: {str(e)}")
            continue
    
    # Remove duplicates
    unique_patents = []
    seen = set()
    for patent in all_patents:
        patent_id = patent.get("patent_number", "")
        if patent_id not in seen:
            seen.add(patent_id)
            unique_patents.append(patent)
    
    return {
        "total_patents": len(unique_patents),
        "patents": unique_patents[:10],  # Top 10
        "sources": [s[0] for s in sources]
    }

__all__ = [
    "search_clinical_trials",
    "search_pubmed",
    "search_patents",
    "search_google_patents",
    "search_uspto_patents",
    "search_free_patents"
]