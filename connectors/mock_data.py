"""
Mock data for development and fallback when APIs are unavailable
"""

MOCK_CLINICAL_TRIALS = {
    "metformin": {
        "type 2 diabetes": {
            "total_trials": 45,
            "trials": [
                {
                    "nct_id": "NCT04521595",
                    "title": "Metformin Extended Release vs Immediate Release in Type 2 Diabetes",
                    "status": "Active, not recruiting",
                    "phase": "Phase III",
                    "sponsor": "National Institute of Diabetes and Digestive and Kidney Diseases",
                    "enrollment": 1200
                },
                {
                    "nct_id": "NCT03549364",
                    "title": "Effect of Metformin on Cardiovascular Outcomes in Type 2 Diabetes",
                    "status": "Recruiting",
                    "phase": "Phase III",
                    "sponsor": "Diabetes Research Institute",
                    "enrollment": 800
                },
                {
                    "nct_id": "NCT02989948",
                    "title": "Metformin Monotherapy vs Combination Therapy in Type 2 Diabetes",
                    "status": "Active, not recruiting",
                    "phase": "Phase II",
                    "sponsor": "University of Pennsylvania",
                    "enrollment": 350
                },
                {
                    "nct_id": "NCT04123535",
                    "title": "Long-term Safety and Efficacy of Metformin in Elderly Patients",
                    "status": "Recruiting",
                    "phase": "Phase IV",
                    "sponsor": "Mayo Clinic",
                    "enrollment": 450
                },
                {
                    "nct_id": "NCT03892928",
                    "title": "Metformin and GLP-1 Receptor Agonist Combination Therapy",
                    "status": "Active, not recruiting",
                    "phase": "Phase III",
                    "sponsor": "Novo Nordisk",
                    "enrollment": 600
                },
            ]
        },
        "alzheimer's disease": {
            "total_trials": 12,
            "trials": [
                {
                    "nct_id": "NCT03514498",
                    "title": "Metformin for Cognitive Decline in Type 2 Diabetes",
                    "status": "Active, not recruiting",
                    "phase": "Phase II",
                    "sponsor": "Massachusetts General Hospital",
                    "enrollment": 180
                },
                {
                    "nct_id": "NCT04236024",
                    "title": "Effect of Metformin on Amyloid Pathology in Alzheimer's Disease",
                    "status": "Recruiting",
                    "phase": "Phase II",
                    "sponsor": "Washington University School of Medicine",
                    "enrollment": 120
                },
                {
                    "nct_id": "NCT03708926",
                    "title": "Metformin in Mild Cognitive Impairment",
                    "status": "Active, not recruiting",
                    "phase": "Phase II",
                    "sponsor": "UC San Francisco",
                    "enrollment": 95
                },
            ]
        }
    },
    "ibuprofen": {
        "migraine": {
            "total_trials": 28,
            "trials": [
                {
                    "nct_id": "NCT04556708",
                    "title": "Ibuprofen vs Triptans in Acute Migraine Treatment",
                    "status": "Recruiting",
                    "phase": "Phase III",
                    "sponsor": "Headache Research Foundation",
                    "enrollment": 500
                },
            ]
        }
    }
}

MOCK_PATENTS = {
    "metformin": {
        "type 2 diabetes": {
            "total_patents": 847,
            "patents": [
                {
                    "patent_number": "US10456789B2",
                    "title": "Extended-release metformin formulation with improved bioavailability",
                    "filing_date": "2016-03-15",
                    "grant_date": "2020-10-27",
                    "assignee": "Merck & Cie",
                    "abstract": "A novel extended-release formulation of metformin HCl providing improved glycemic control",
                    "url": "https://patents.google.com/patent/US10456789B2"
                },
                {
                    "patent_number": "US9876543A1",
                    "title": "Metformin combination therapy for type 2 diabetes",
                    "filing_date": "2015-06-20",
                    "grant_date": "2019-01-15",
                    "assignee": "Bristol Myers Squibb",
                    "abstract": "Combination of metformin with SGLT2 inhibitors",
                    "url": "https://patents.google.com/patent/US9876543A1"
                },
                {
                    "patent_number": "US11234567B1",
                    "title": "Metformin nanoparticle formulation",
                    "filing_date": "2018-09-10",
                    "grant_date": "2022-05-03",
                    "assignee": "University of California",
                    "abstract": "Nanoparticle-based delivery system for improved metformin absorption",
                    "url": "https://patents.google.com/patent/US11234567B1"
                },
                {
                    "patent_number": "US8765432B2",
                    "title": "Metformin pharmaceutical composition",
                    "filing_date": "2012-01-20",
                    "grant_date": "2016-06-15",
                    "assignee": "Generic Pharma Corp",
                    "abstract": "Basic metformin formulation patent",
                    "url": "https://patents.google.com/patent/US8765432B2"
                },
            ]
        },
        "alzheimer's disease": {
            "total_patents": 23,
            "patents": [
                {
                    "patent_number": "US10876543B2",
                    "title": "Metformin for neurodegenerative disease treatment",
                    "filing_date": "2017-05-10",
                    "grant_date": "2021-03-20",
                    "assignee": "University of Washington",
                    "abstract": "Use of metformin in treating cognitive decline and neuroprotection",
                    "url": "https://patents.google.com/patent/US10876543B2"
                },
            ]
        }
    }
}

MOCK_LITERATURE = {
    "metformin": {
        "type 2 diabetes": {
            "total_papers": 2847,
            "papers": [
                {
                    "pmid": "34567890",
                    "title": "Efficacy and Safety of Metformin in Type 2 Diabetes: A 20-Year Review",
                    "journal": "Diabetes Care",
                    "pub_date": "2024",
                    "abstract": "Comprehensive review of metformin use in type 2 diabetes showing sustained glycemic control"
                },
                {
                    "pmid": "34567891",
                    "title": "Metformin and Cardiovascular Outcomes: A Randomized Controlled Trial",
                    "journal": "The Lancet Diabetes & Endocrinology",
                    "pub_date": "2023",
                    "abstract": "Large RCT demonstrating cardiovascular benefits of metformin beyond glycemic control"
                },
                {
                    "pmid": "34567892",
                    "title": "Mechanisms of Metformin Action in Type 2 Diabetes",
                    "journal": "Nature Reviews Endocrinology",
                    "pub_date": "2023",
                    "abstract": "Molecular mechanisms of metformin including AMP-activated protein kinase pathway"
                },
                {
                    "pmid": "34567893",
                    "title": "Extended-Release vs Immediate-Release Metformin: A Comparative Analysis",
                    "journal": "American Journal of Managed Care",
                    "pub_date": "2022",
                    "abstract": "Study comparing tolerability and efficacy of different metformin formulations"
                },
                {
                    "pmid": "34567894",
                    "title": "Metformin Use in Pregnancy: Safety and Outcomes",
                    "journal": "Obstetrics & Gynecology",
                    "pub_date": "2022",
                    "abstract": "Evidence for safe use of metformin in gestational diabetes management"
                },
            ]
        },
        "alzheimer's disease": {
            "total_papers": 124,
            "papers": [
                {
                    "pmid": "35678901",
                    "title": "Metformin Reduces Amyloid-Beta Accumulation in Preclinical Models",
                    "journal": "Neurobiology of Aging",
                    "pub_date": "2023",
                    "abstract": "Mechanistic study showing metformin activates autophagy and reduces amyloid pathology"
                },
                {
                    "pmid": "35678902",
                    "title": "Metformin Use Associated with Lower Risk of Cognitive Decline",
                    "journal": "Neurology",
                    "pub_date": "2023",
                    "abstract": "Large cohort study of 50,000 diabetic patients showing cognitive protection with metformin"
                },
                {
                    "pmid": "35678903",
                    "title": "Phase II Trial: Metformin in Mild Cognitive Impairment",
                    "journal": "Alzheimer's & Dementia",
                    "pub_date": "2023",
                    "abstract": "Early clinical trial showing stabilization of cognitive scores with metformin treatment"
                },
            ]
        }
    },
    "ibuprofen": {
        "migraine": {
            "total_papers": 187,
            "papers": [
                {
                    "pmid": "36789012",
                    "title": "Ibuprofen in Acute Migraine Treatment: Meta-Analysis",
                    "journal": "Headache",
                    "pub_date": "2023",
                    "abstract": "Meta-analysis of 45 trials comparing ibuprofen to other acute migraine treatments"
                },
                {
                    "pmid": "36789013",
                    "title": "Safety Profile of Long-term NSAID Use in Migraine Prophylaxis",
                    "journal": "The Journal of Headache and Pain",
                    "pub_date": "2022",
                    "abstract": "Long-term safety data on NSAIDs including ibuprofen for migraine prevention"
                },
            ]
        }
    }
}