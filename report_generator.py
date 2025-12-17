from fpdf import FPDF
from datetime import datetime
import os
import json
from typing import Dict, Any
import textwrap

class EnhancedReportGenerator:
    """Professional report generator with multiple output formats"""
    
    def __init__(self, report_data: Dict[str, Any]):
        self.report_data = report_data
        self.colors = {
            "primary": (30, 136, 229),      # Blue
            "success": (76, 175, 80),       # Green
            "warning": (255, 193, 7),       # Amber
            "danger": (244, 67, 54),        # Red
            "dark": (33, 33, 33),           # Dark gray
            "light": (240, 240, 240)        # Light gray
        }
    
    def generate_pdf(self, filename: str = "research_report.pdf") -> str:
        """Generate professional PDF report"""
        
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            
            # Load fonts
            self._setup_fonts(pdf)
            
            # Generate sections
            self._add_cover(pdf)
            pdf.add_page()
            self._add_executive_summary(pdf)
            pdf.add_page()
            self._add_clinical_trials_section(pdf)
            pdf.add_page()
            self._add_patent_section(pdf)
            pdf.add_page()
            self._add_literature_section(pdf)
            pdf.add_page()
            self._add_recommendations_section(pdf)
            pdf.add_page()
            self._add_technical_details(pdf)
            
            # Save
            pdf.output(filename)
            print(f"✅ PDF report generated: {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Error generating PDF: {str(e)}")
            raise
    
    def _setup_fonts(self, pdf):
        """Setup font with fallback"""
        try:
            base_path = os.path.dirname(__file__)
            regular = os.path.join(base_path, "DejaVuSans.ttf")
            bold = os.path.join(base_path, "DejaVuSans-Bold.ttf")
            
            if os.path.exists(regular) and os.path.exists(bold):
                pdf.add_font("DejaVu", "", regular, uni=True)
                pdf.add_font("DejaVu", "B", bold, uni=True)
                pdf.set_font("DejaVu", "", 11)
            else:
                pdf.set_font("Arial", "", 11)
        except Exception as e:
            print(f"Font setup warning: {str(e)}")
            pdf.set_font("Arial", "", 11)
    
    def _add_cover(self, pdf):
        """Add professional cover page"""
        
        # Add colored background rectangle (FIXED for newer fpdf2)
        pdf.set_fill_color(*self.colors["primary"])
        pdf.rect(0, 0, pdf.w, 80, style='F')  # 'F' = fill
        
        pdf.set_text_color(255, 255, 255)
        pdf.set_font_size(28)
        pdf.cell(0, 30, "Pharmaceutical Research Report", ln=True, align="C")
        
        pdf.set_font_size(14)
        pdf.cell(0, 10, "Drug Repurposing Opportunity Analysis", ln=True, align="C")
        
        pdf.set_text_color(*self.colors["dark"])
        pdf.ln(20)
        
        # Report details
        pdf.set_font_size(12)
        data = self.report_data.get("metadata", {})
        
        pdf.cell(0, 10, f"Drug: {data.get('drug', 'N/A')}", ln=True)
        pdf.cell(0, 10, f"Indication: {data.get('indication', 'N/A')}", ln=True)
        pdf.cell(0, 10, f"Generated: {data.get('timestamp', 'N/A')}", ln=True)
        pdf.cell(0, 10, f"Execution Time: {data.get('execution_time_seconds', 0):.2f}s", ln=True)
    
    def _add_executive_summary(self, pdf):
        """Add executive summary"""
        
        self._add_section_header(pdf, "Executive Summary")
        
        synthesis = self.report_data.get("ai_synthesis", {})
        
        # Opportunity Score
        score = synthesis.get("overall_opportunity_score", "N/A")
        pdf.set_font_size(16)
        pdf.cell(0, 10, f"Opportunity Score: {score}/100", ln=True)
        
        # Verdicts
        pdf.set_font_size(11)
        pdf.ln(5)
        
        clinical = synthesis.get("clinical_verdict", "N/A")
        color = self.colors["success"] if clinical == "GO" else self.colors["warning"]
        pdf.set_text_color(*color)
        pdf.cell(0, 10, f"Clinical Verdict: {clinical}", ln=True)
        
        patent = synthesis.get("patent_verdict", "N/A")
        color = self.colors["success"] if patent == "GO" else self.colors["warning"]
        pdf.set_text_color(*color)
        pdf.cell(0, 10, f"Patent Verdict: {patent}", ln=True)
        
        # Key sections
        pdf.set_text_color(*self.colors["dark"])
        pdf.ln(5)
        
        self._add_subsection(pdf, "Scientific Evidence", synthesis.get("scientific_evidence", "N/A"))
        self._add_subsection(pdf, "Confidence Level", synthesis.get("confidence_level", "N/A").upper())
        self._add_subsection(pdf, "Investment Potential", synthesis.get("investment_potential", "N/A"))
        self._add_subsection(pdf, "Timeline Estimate", f"{synthesis.get('timeline_estimate', 'N/A')} months")
    
    def _add_clinical_trials_section(self, pdf):
        """Add clinical trials analysis"""
        
        self._add_section_header(pdf, "Clinical Trial Pipeline")
        
        trials_data = self.report_data.get("clinical_trials", {}).get("data", {})
        summary = trials_data.get("summary", {})
        metrics = trials_data.get("key_metrics", {})
        insights = trials_data.get("insights", [])
        
        # Key metrics
        pdf.set_font_size(11)
        pdf.cell(0, 8, f"Total Trials Found: {summary.get('total_trials', 0)}", ln=True)
        pdf.cell(0, 8, f"Active Trials: {metrics.get('active_trials', 0)}", ln=True)
        pdf.cell(0, 8, f"Recruiting: {metrics.get('recruiting_trials', 0)}", ln=True)
        pdf.cell(0, 8, f"Completed: {metrics.get('completed_trials', 0)}", ln=True)
        
        # Insights
        if insights:
            pdf.ln(5)
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["primary"])
            pdf.cell(0, 8, "Key Insights:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for insight in insights[:5]:
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                
                safe_text = insight.replace("•", "-")  # replace bullet if font issues
                wrapped_text = "\n".join(textwrap.wrap(safe_text, width=90))
                pdf.multi_cell(0, 6, f"- {wrapped_text}")

        
        # Top trials
        trials = trials_data.get("trials", [])[:3]
        if trials:
            pdf.ln(5)
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["primary"])
            pdf.cell(0, 8, "Top Clinical Trials:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for trial in trials:
                if pdf.get_y() > pdf.page_break_trigger - 15:
                    pdf.add_page()
                
                pdf.set_font_size(9)
                title = trial.get("title", "N/A")[:70]
                pdf.multi_cell(0, 5, f"NCT: {trial.get('nct_id', 'N/A')} | {title}")
                pdf.cell(0, 4, f"Phase: {trial.get('phase', 'N/A')} | Status: {trial.get('status', 'N/A')}", ln=True)
                pdf.ln(2)
    
    def _add_patent_section(self, pdf):
        """Add patent landscape section"""
        
        self._add_section_header(pdf, "Patent Landscape Analysis")
        
        patent_data = self.report_data.get("patents", {}).get("data", {})
        summary = patent_data.get("summary", {})
        fto = patent_data.get("freedom_to_operate", {})
        
        # FTO Assessment
        pdf.set_font_size(11)
        risk = fto.get("overall_risk", "UNKNOWN")
        color = self.colors["success"] if risk == "LOW" else (self.colors["warning"] if risk == "MEDIUM" else self.colors["danger"])
        
        pdf.set_text_color(*color)
        pdf.cell(0, 8, f"FTO Risk Level: {risk}", ln=True)
        
        pdf.set_text_color(*self.colors["dark"])
        pdf.cell(0, 8, f"Total Patents: {summary.get('total_patents', 0)}", ln=True)
        pdf.cell(0, 8, f"Blocking Patents: {fto.get('blocking_patents', 0)}", ln=True)
        
        # Assessment
        pdf.ln(5)
        assessment = fto.get("assessment", "N/A")
        pdf.multi_cell(0, 6, assessment)
        
        # Recommendations
        recommendations = patent_data.get("recommendations", [])
        if recommendations:
            pdf.ln(5)
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["primary"])
            pdf.cell(0, 8, "IP Recommendations:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for rec in recommendations[:3]:
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                width = pdf.w - pdf.l_margin - pdf.r_margin
                if width <= 0:
                    width = 1  # fallback
                pdf.multi_cell(width, 6, f"- {rec}")


    
    def _add_literature_section(self, pdf):
        """Add scientific literature section"""
        
        self._add_section_header(pdf, "Scientific Literature Analysis")
        
        lit_data = self.report_data.get("literature", {}).get("data", {})
        summary = lit_data.get("summary", {})
        evidence = lit_data.get("evidence_level", {})
        findings = lit_data.get("key_findings", [])
        
        # Evidence summary
        pdf.set_font_size(11)
        pdf.cell(0, 8, f"Total Papers Found: {summary.get('total_papers', 0)}", ln=True)
        pdf.cell(0, 8, f"Evidence Level: {evidence.get('level', 'UNKNOWN')}", ln=True)
        pdf.cell(0, 8, f"Quality: {evidence.get('quality', 'N/A')}", ln=True)
        
        # Key findings
        if findings:
            pdf.ln(5)
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["primary"])
            pdf.cell(0, 8, "Key Publications:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for i, finding in enumerate(findings[:3], 1):
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                
                title = finding.get("title", "N/A")[:60]
                pdf.multi_cell(0, 5, f"{i}. {title}")
                pdf.cell(0, 4, f"   {finding.get('journal', 'N/A')} ({finding.get('year', 'N/A')})", ln=True)
    
    def _add_recommendations_section(self, pdf):
        """Add strategic recommendations"""
        
        self._add_section_header(pdf, "Strategic Recommendations")
        
        synthesis = self.report_data.get("ai_synthesis", {})
        
        # Risks
        risks = synthesis.get("top_3_risks", [])
        if risks:
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["danger"])
            pdf.cell(0, 8, "Top Risks:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for risk in risks[:3]:
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                pdf.multi_cell(0, 6, f"• {risk}")
        
        # Opportunities
        pdf.ln(5)
        opportunities = synthesis.get("top_3_opportunities", [])
        if opportunities:
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["success"])
            pdf.cell(0, 8, "Top Opportunities:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for opp in opportunities[:3]:
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                pdf.multi_cell(0, 6, f"• {opp}")
        
        # Next steps
        pdf.ln(5)
        next_steps = synthesis.get("next_steps", [])
        if next_steps:
            pdf.set_font_size(10)
            pdf.set_text_color(*self.colors["primary"])
            pdf.cell(0, 8, "Next Steps:", ln=True)
            
            pdf.set_text_color(*self.colors["dark"])
            for step in next_steps[:4]:
                if pdf.get_y() > pdf.page_break_trigger - 10:
                    pdf.add_page()
                pdf.multi_cell(0, 6, f"• {step}")
    
    def _add_technical_details(self, pdf):
        """Add technical details and metadata"""
        
        self._add_section_header(pdf, "Technical Details")
        
        metadata = self.report_data.get("agent_metadata", {})
        
        pdf.set_font_size(10)
        for agent, details in metadata.items():
            desc = details.get('agent', agent) if isinstance(details, dict) else agent
            pdf.cell(0, 6, f"{desc}", ln=True)
            
            exec_time = details.get('execution_time_ms', 0) if isinstance(details, dict) else 0
            pdf.cell(0, 5, f"  Execution Time: {exec_time}", ln=True)
        
        # Footer
        pdf.ln(10)
        pdf.set_font_size(8)
        pdf.set_text_color(150, 150, 150)
        pdf.cell(0, 5, "---", ln=True)
        pdf.cell(0, 5, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        pdf.cell(0, 5, "© 2024 Pharmaceutical Research AI | Confidential", ln=True)
    
    def _add_section_header(self, pdf, title):
        """Add formatted section header"""
        pdf.set_font_size(14)
        pdf.set_text_color(*self.colors["primary"])
        pdf.cell(0, 10, title, ln=True)
        
        # Underline
        pdf.set_draw_color(*self.colors["primary"])
        pdf.line(15, pdf.get_y(), pdf.w - 15, pdf.get_y())
        pdf.ln(5)
        
        pdf.set_text_color(*self.colors["dark"])
    
    def _add_subsection(self, pdf, title, content):
        """Add subsection with title and content"""
        pdf.set_font_size(10)
        pdf.set_text_color(*self.colors["primary"])
        pdf.cell(0, 6, f"{title}:", ln=True)
        
        pdf.set_text_color(*self.colors["dark"])
        pdf.set_font_size(10)
        pdf.multi_cell(0, 5, str(content))
        pdf.ln(3)
    
    def generate_json(self, filename: str = "research_report.json") -> str:
        """Generate JSON report"""
        try:
            with open(filename, 'w') as f:
                json.dump(self.report_data, f, indent=2, default=str)
            print(f"✅ JSON report generated: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Error generating JSON: {str(e)}")
            raise
    
    def generate_html(self, filename: str = "research_report.html") -> str:
        """Generate HTML report for web viewing"""
        
        try:
            html = self._build_html()
            
            with open(filename, 'w') as f:
                f.write(html)
            print(f"✅ HTML report generated: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Error generating HTML: {str(e)}")
            raise
    
    def _build_html(self) -> str:
        """Build HTML content"""
        
        metadata = self.report_data.get("metadata", {})
        synthesis = self.report_data.get("ai_synthesis", {})
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Pharmaceutical Research Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            margin: 0;
            padding: 20px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1, h2, h3 {{
            color: #1E88E5;
            border-bottom: 2px solid #1E88E5;
            padding-bottom: 10px;
        }}
        .header {{
            background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            border: none;
        }}
        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #1E88E5;
        }}
        .metric-value {{
            font-size: 2em;
            font-weight: bold;
            color: #1E88E5;
        }}
        .metric-label {{
            color: #666;
            font-size: 0.9em;
        }}
        .verdict {{
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
            font-weight: bold;
        }}
        .verdict.go {{
            background: #E8F5E9;
            color: #2E7D32;
            border-left: 4px solid #4CAF50;
        }}
        .verdict.no-go {{
            background: #FFEBEE;
            color: #C62828;
            border-left: 4px solid #F44336;
        }}
        .section {{
            margin: 30px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        .insight {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #4CAF50;
            border-radius: 4px;
        }}
        .risk {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #F44336;
            border-radius: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #1E88E5;
            color: white;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #ddd;
            text-align: center;
            color: #999;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Pharmaceutical Research Report</h1>
            <p>Drug Repurposing Opportunity Analysis</p>
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-label">Drug</div>
                <div class="metric-value">{metadata.get('drug', 'N/A')}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Indication</div>
                <div class="metric-value">{metadata.get('indication', 'N/A')}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Opportunity Score</div>
                <div class="metric-value">{synthesis.get('overall_opportunity_score', 'N/A')}/100</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Execution Time</div>
                <div class="metric-value">{metadata.get('execution_time_seconds', 0):.2f}s</div>
            </div>
        </div>
        
        <h2>Executive Summary</h2>
        <div class="section">
            <h3>Analysis Results</h3>
            <p><strong>Clinical Verdict:</strong> {synthesis.get('clinical_verdict', 'N/A')}</p>
            <p><strong>Patent Verdict:</strong> {synthesis.get('patent_verdict', 'N/A')}</p>
            <p><strong>Scientific Evidence:</strong> {synthesis.get('scientific_evidence', 'N/A')}</p>
            <p><strong>Investment Potential:</strong> {synthesis.get('investment_potential', 'N/A')}</p>
            <p><strong>Timeline:</strong> {synthesis.get('timeline_estimate', 'N/A')} months</p>
            <p><strong>Confidence:</strong> {synthesis.get('confidence_level', 'N/A').upper()}</p>
        </div>
        
        <div class="footer">
            <p>Generated: {metadata.get('timestamp', 'N/A')}</p>
            <p>© 2024 Pharmaceutical Research AI | Confidential</p>
        </div>
    </div>
</body>
</html>
"""
        return html


def generate_pdf_report(report_data: Dict[str, Any], filename: str = "research_report.pdf") -> str:
    """Wrapper function for backward compatibility"""
    generator = EnhancedReportGenerator(report_data)
    return generator.generate_pdf(filename)


def generate_html_report(report_data: Dict[str, Any], filename: str = "research_report.html") -> str:
    """Generate HTML report"""
    generator = EnhancedReportGenerator(report_data)
    return generator.generate_html(filename)


def generate_json_report(report_data: Dict[str, Any], filename: str = "research_report.json") -> str:
    """Generate JSON report"""
    generator = EnhancedReportGenerator(report_data)
    return generator.generate_json(filename)