"""
Report Formatter Module
Handles formatting and structure of inspection reports.
"""

from typing import List, Dict, Any
from datetime import datetime


class ReportFormatter:
    """Handles formatting of inspection reports."""
    
    LINE_WIDTH = 80
    
    @staticmethod
    def format_report(defects: List[Dict[str, Any]], summary: str,
                     original_df_count: int) -> str:
        """
        Format the complete inspection report.
        
        Args:
            defects: List of enhanced defect information
            summary: Executive summary text
            original_df_count: Number of defects in original data
            
        Returns:
            Formatted report as string
        """
        formatter = ReportFormatter()
        report_lines = []
        
        # Header
        report_lines.extend(formatter._format_header())
        
        # Executive Summary
        report_lines.extend(formatter._format_summary(summary))
        
        # Statistics
        report_lines.extend(formatter._format_statistics(defects))
        
        # Detailed Defect Reports
        report_lines.extend(formatter._format_defect_details(defects))
        
        # Recommendations
        report_lines.extend(formatter._format_recommendations(defects))
        
        # Footer
        report_lines.extend(formatter._format_footer())
        
        return "\n".join(report_lines)
    
    def _format_header(self) -> List[str]:
        """Format report header."""
        return [
            "=" * self.LINE_WIDTH,
            "COMPREHENSIVE INSPECTION REPORT",
            "=" * self.LINE_WIDTH,
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ""
        ]
    
    def _format_summary(self, summary: str) -> List[str]:
        """Format executive summary section."""
        return [
            "EXECUTIVE SUMMARY",
            "-" * self.LINE_WIDTH,
            summary,
            ""
        ]
    
    def _format_statistics(self, defects: List[Dict[str, Any]]) -> List[str]:
        """Format inspection statistics section."""
        total = len(defects)
        if total == 0:
            return []
        
        high_conf = sum(1 for d in defects if d.get('confidence_score', 0) >= 0.8)
        med_conf = sum(1 for d in defects if 0.5 <= d.get('confidence_score', 0) < 0.8)
        low_conf = sum(1 for d in defects if d.get('confidence_score', 0) < 0.5)
        
        return [
            "INSPECTION STATISTICS",
            "-" * self.LINE_WIDTH,
            f"Total Defects Detected: {total}",
            f"High Confidence (≥80%): {high_conf} ({high_conf/total*100:.1f}%)",
            f"Medium Confidence (50-79%): {med_conf} ({med_conf/total*100:.1f}%)",
            f"Low Confidence (<50%): {low_conf} ({low_conf/total*100:.1f}%)",
            ""
        ]
    
    def _format_defect_details(self, defects: List[Dict[str, Any]]) -> List[str]:
        """Format detailed defect analysis section."""
        lines = [
            "DETAILED DEFECT ANALYSIS",
            "-" * self.LINE_WIDTH
        ]
        
        for i, defect in enumerate(defects, 1):
            lines.extend(self._format_single_defect(defect, i))
            lines.append("-" * self.LINE_WIDTH)
        
        return lines
    
    def _format_single_defect(self, defect: Dict[str, Any], defect_num: int) -> List[str]:
        """Format a single defect entry."""
        lines = [
            f"\nDefect #{defect_num}",
            f"Type: {defect.get('defect_type', 'Unknown')}",
            f"Confidence Score: {defect.get('confidence_score', 0):.2%}",
            f"Confidence Assessment: {defect.get('confidence_assessment', 'N/A').upper()}"
        ]
        
        if defect.get('location'):
            lines.append(f"Location: {defect['location']}")
        if defect.get('severity'):
            lines.append(f"Severity: {defect['severity']}")
        
        lines.extend([
            f"\nDescription:",
            f"  {defect.get('description', 'No description available')}",
            f"\nRecommendations:"
        ])
        
        recommendations = defect.get('recommendations', [])
        if isinstance(recommendations, list):
            for rec in recommendations:
                lines.append(f"  • {rec}")
        else:
            lines.append(f"  • {recommendations}")
        
        lines.extend([
            f"\nPotential Impact:",
            f"  {defect.get('impact', 'Requires assessment')}"
        ])
        
        return lines
    
    def _format_recommendations(self, defects: List[Dict[str, Any]]) -> List[str]:
        """Format overall recommendations section."""
        lines = [
            "\nOVERALL RECOMMENDATIONS",
            "-" * self.LINE_WIDTH
        ]
        
        # High priority actions
        high_priority = [d for d in defects if d.get('confidence_score', 0) >= 0.8]
        if high_priority:
            lines.append("\nHigh Priority Actions (High Confidence Detections):")
            for defect in high_priority:
                location = defect.get('location', 'detected location')
                defect_type = defect.get('defect_type', 'defect')
                lines.append(f"  • Address {defect_type} at {location}")
        
        # General recommendations
        lines.extend([
            "\nGeneral Recommendations:",
            "  • Review all high-confidence detections immediately",
            "  • Conduct manual verification for medium-confidence detections",
            "  • Schedule follow-up inspection for low-confidence detections",
            "  • Document all remediation actions taken",
            "  • Implement preventive measures based on defect patterns"
        ])
        
        return lines
    
    def _format_footer(self) -> List[str]:
        """Format report footer."""
        return [
            "\n" + "=" * self.LINE_WIDTH,
            "END OF REPORT",
            "=" * self.LINE_WIDTH
        ]




