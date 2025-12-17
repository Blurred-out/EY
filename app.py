import streamlit as st
import uuid
from master_agent import PharmacaResearchAgent
from report_generator import EnhancedReportGenerator, generate_pdf_report, generate_html_report, generate_json_report
from database import save_research_session, get_research_session
import pandas as pd
import json
import os
import logging

logger = logging.getLogger(__name__)

# Page config
st.set_page_config(
    page_title="💊 Pharma Research Agent",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .success-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .danger-box {
        background: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("🔬 Pharmaceutical Repurposing Opportunity Analyzer")
st.markdown("*AI-powered multi-agent research system • Powered by Gemini + Specialized Agents*")

# ===================== SIDEBAR =====================
with st.sidebar:
    st.header("📋 Research Parameters")
    
    drug_name = st.text_input(
        "🧪 Drug Name",
        placeholder="e.g., Metformin, Ibuprofen, Aspirin",
        help="Enter the generic drug name"
    )
    
    indication = st.text_input(
        "🏥 Target Indication",
        placeholder="e.g., Alzheimer's, Parkinson's, Cancer",
        help="Enter the disease or condition you want to explore"
    )
    
    st.markdown("---")
    st.markdown("### 🤖 System Architecture")
    st.markdown("""
    **3 Specialized Agents:**
    - 🏥 Clinical Trials Agent
    - 📜 Patent Agent  
    - 📰 Literature Agent
    
    **Powered By:**
    - Google Gemini 2.5
    - ClinicalTrials.gov API
    - USPTO PatentsView API
    - PubMed E-utilities
    """)
    
    st.markdown("---")
    st.markdown("### ℹ️ Features")
    st.markdown("""
    ✅ Parallel agent execution
    ✅ AI-powered synthesis
    ✅ Multi-format reports (PDF, JSON, HTML)
    ✅ Professional visualizations
    ✅ Cached API responses
    """)

# ===================== MAIN CONTENT =====================
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    search_button = st.button("🚀 Start Research", type="primary", use_container_width=True)

with col2:
    st.metric("Agents", "3", delta="Parallel")

with col3:
    st.metric("Cost", "$0.01", delta="Budget ✅")

# ===================== RESEARCH EXECUTION =====================
if search_button:
    if not drug_name or not indication:
        st.error("❌ Please enter both Drug Name and Indication")
    else:
        with st.spinner("🔍 Multi-agent system executing research..."):
            
            # Generate unique ID
            research_id = str(uuid.uuid4())
            
            # Initialize master agent
            agent = PharmacaResearchAgent()
            
            # Execute research
            try:
                research_report = agent.research(drug_name, indication)
                
                # Save to database
                save_research_session(
                    research_id,
                    drug_name,
                    indication,
                    research_report
                )
                
                # Store in session state
                st.session_state.research_id = research_id
                st.session_state.research_report = research_report
                
                st.success("✅ Research Complete!")
                
            except Exception as e:
                st.error(f"❌ Error during research: {str(e)}")
                logger.exception("Research error")

# ===================== DISPLAY RESULTS =====================
if "research_report" in st.session_state:
    report = st.session_state.research_report
    research_id = st.session_state.research_id
    
    st.markdown("---")
    st.markdown("## 📊 Comprehensive Analysis Results")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📌 Summary",
        "🏥 Clinical Trials",
        "📰 Literature",
        "🤖 AI Analysis",
        "📥 Download"
    ])

    
    # TAB 1: Executive Summary
    with tab1:
        st.markdown("### 📋 Executive Summary")
        
        synthesis = report.get("ai_synthesis", {})
        
        # Key Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            score = synthesis.get("overall_opportunity_score", 0)
            st.metric("Opportunity Score", f"{score}/100", delta=f"{score-50:+.0f} vs baseline")
        
        with col2:
            clinical = synthesis.get("clinical_verdict", "UNKNOWN")
            color = "🟢" if clinical == "GO" else "🔴" if clinical == "NO-GO" else "🟡"
            st.metric("Clinical Verdict", f"{color} {clinical}")
        
        with col3:
            patent = synthesis.get("patent_verdict", "UNKNOWN")
            color = "🟢" if patent == "GO" else "🔴" if patent == "NO-GO" else "🟡"
            st.metric("Patent Verdict", f"{color} {patent}")
        
        with col4:
            confidence = synthesis.get("confidence_level", "medium").upper()
            st.metric("Confidence", confidence)
        
        # Summary sections
        st.markdown("#### Scientific Evidence")
        st.markdown(synthesis.get("scientific_evidence", "N/A"))
        
        st.markdown("#### Investment Potential")
        st.markdown(synthesis.get("investment_potential", "N/A"))
        
        st.markdown("#### Timeline Estimate")
        timeline = synthesis.get("timeline_estimate", "N/A")
        st.markdown(f"**{timeline} months** for development and commercialization")
    
    # TAB 2: Clinical Trials
    with tab2:
        st.markdown("### 🏥 Clinical Trial Pipeline")
        
        trials_data = report.get("clinical_trials", {}).get("data", {})
        summary = trials_data.get("summary", {})
        metrics = trials_data.get("key_metrics", {})
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Trials", summary.get("total_trials", 0))
        with col2:
            st.metric("Active", metrics.get("active_trials", 0))
        with col3:
            st.metric("Recruiting", metrics.get("recruiting_trials", 0))
        with col4:
            st.metric("Completed", metrics.get("completed_trials", 0))
        
        # Insights
        st.markdown("#### Key Insights")
        insights = trials_data.get("insights", [])
        for insight in insights:
            st.markdown(f"• {insight}")
        
        # Trials table
        trials = trials_data.get("trials", [])
        if trials:
            st.markdown("#### Active Trials")
            trials_df = pd.DataFrame(trials)
            st.dataframe(trials_df, use_container_width=True, hide_index=True)
        else:
            st.info("No clinical trials found")
    
    # TAB 3: Patents
    # with tab3:
    #     st.markdown("### 📜 Patent Landscape")
        
    #     patent_data = report.get("patents", {}).get("data", {})
    #     summary = patent_data.get("summary", {})
    #     fto = patent_data.get("freedom_to_operate", {})
        
    #     col1, col2, col3 = st.columns(3)
    #     with col1:
    #         st.metric("Total Patents", summary.get("total_patents", 0))
    #     with col2:
    #         risk = fto.get("overall_risk", "UNKNOWN")
    #         color = "🟢" if risk == "LOW" else "🟡" if risk == "MEDIUM" else "🔴"
    #         st.metric("FTO Risk", f"{color} {risk}")
    #     with col3:
    #         st.metric("Blocking Patents", fto.get("blocking_patents", 0))
        
    #     # Assessment
    #     st.markdown("#### Freedom to Operate Assessment")
    #     st.markdown(fto.get("assessment", "N/A"))
        
    #     # Recommendations
    #     recommendations = patent_data.get("recommendations", [])
    #     if recommendations:
    #         st.markdown("#### IP Recommendations")
    #         for rec in recommendations:
    #             st.markdown(f"• {rec}")
        
    #     # Patents table
    #     patents = patent_data.get("patents", [])
    #     if patents:
    #         st.markdown("#### Patent Details")
    #         patents_df = pd.DataFrame(patents)
    #         st.dataframe(patents_df, use_container_width=True, hide_index=True)
    
    # TAB 4: Literature
    with tab3:
        st.markdown("### 📰 Scientific Literature")
        
        lit_data = report.get("literature", {}).get("data", {})
        summary = lit_data.get("summary", {})
        evidence = lit_data.get("evidence_level", {})
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Papers", summary.get("total_papers", 0))
        with col2:
            st.metric("Evidence Level", evidence.get("level", "UNKNOWN"))
        with col3:
            st.metric("Quality", evidence.get("quality", "N/A"))
        
        # Key findings
        findings = lit_data.get("key_findings", [])
        if findings:
            st.markdown("#### Top Publications")
            for i, finding in enumerate(findings[:5], 1):
                with st.expander(f"{i}. {finding.get('title', 'Untitled')[:70]}..."):
                    st.markdown(f"**Journal:** {finding.get('journal', 'N/A')}")
                    st.markdown(f"**Year:** {finding.get('year', 'N/A')}")
        
        # Papers table
        papers = lit_data.get("papers", [])
        if papers:
            st.markdown("#### Paper Details")
            papers_df = pd.DataFrame(papers)
            st.dataframe(papers_df, use_container_width=True, hide_index=True)
    
    # TAB 5: AI Analysis
    with tab4:
        st.markdown("### 🤖 AI-Powered Analysis")
        
        synthesis = report.get("ai_synthesis", {})
        
        # Risks
        st.markdown("#### 🔴 Top Risks")
        risks = synthesis.get("top_3_risks", [])
        for i, risk in enumerate(risks, 1):
            st.markdown(f"{i}. {risk}")
        
        # Opportunities
        st.markdown("#### 🟢 Top Opportunities")
        opportunities = synthesis.get("top_3_opportunities", [])
        for i, opp in enumerate(opportunities, 1):
            st.markdown(f"{i}. {opp}")
        
        # Next steps
        st.markdown("#### 📋 Recommended Next Steps")
        next_steps = synthesis.get("next_steps", [])
        for i, step in enumerate(next_steps, 1):
            st.markdown(f"{i}. {step}")
        
        # Raw JSON
        with st.expander("📄 View Raw AI Response"):
            st.json(synthesis)
    
    # # TAB 6: Download
    # with tab5:
        # st.markdown("### 📥 Download Reports")
        
        # generator = EnhancedReportGenerator(report)
        
        # col1, col2, col3 = st.columns(3)
        
        # with col1:
        #     if st.button("📄 Generate PDF", use_container_width=True):
        #         pdf_file = f"report_{research_id}.pdf"
        #         generator.generate_pdf(pdf_file)
        #         with open(pdf_file, "rb") as f:
        #             st.download_button(
        #                 label="📥 Download PDF",
        #                 data=f.read(),
        #                 file_name=pdf_file,
        #                 mime="application/pdf",
        #                 use_container_width=True
        #             )
        
        # with col2:
        #     if st.button("🌐 Generate HTML", use_container_width=True):
        #         html_file = f"report_{research_id}.html"
        #         generator.generate_html(html_file)
        #         with open(html_file, "rb") as f:
        #             st.download_button(
        #                 label="📥 Download HTML",
        #                 data=f.read(),
        #                 file_name=html_file,
        #                 mime="text/html",
        #                 use_container_width=True
        #             )
        
        # with col3:
        #     if st.button("📊 Download JSON", use_container_width=True):
        #         json_file = f"report_{research_id}.json"
        #         generator.generate_json(json_file)
        #         with open(json_file, "r") as f:
        #             st.download_button(
        #                 label="📥 Download JSON",
        #                 data=f.read(),
        #                 file_name=json_file,
        #                 mime="application/json",
        #                 use_container_width=True
        #             )
        
        # # Execution metrics
        # st.markdown("---")
        # st.markdown("### ⚡ Execution Metrics")
        
        # metadata = report.get("metadata", {})
        # col1, col2 = st.columns(2)
        
        # with col1:
        #     st.metric("Total Execution Time", f"{metadata.get('execution_time_seconds', 0):.2f}s")
        
        # with col2:
        #     agent_count = len(report.get("agent_metadata", {}))
        #     st.metric("Agents Executed", agent_count)
        
        # # Agent details
        # with st.expander("📊 Agent Execution Details"):
        #     agent_metadata = report.get("agent_metadata", {})
        #     for agent_name, details in agent_metadata.items():
        #         st.markdown(f"**{details.get('description', agent_name)}**")
        #         st.markdown(f"Execution Time: {details.get('execution_time_ms', 0):.2f}ms")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    🧠 <strong>Pharma Intelligence Multi-Agent System</strong> | 
    3 Specialized Agents + AI Synthesis | 
    <em>Accelerating Drug Discovery Through Intelligent Automation</em>
</div>
""", unsafe_allow_html=True)