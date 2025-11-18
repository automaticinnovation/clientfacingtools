"""Report generation engine with PDF and multi-format support."""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import plotly.graph_objects as go
import plotly.express as px
from shared.config import Config
from shared.data_utils import export_dataframe
from loguru import logger


class ReportEngine:
    """Engine for generating reports in multiple formats."""

    def __init__(self):
        self.output_dir = Config.REPORT_STORAGE_PATH
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        name: str,
        sources: List[str],
        format: str = 'pdf',
        options: Optional[Dict[str, Any]] = None
    ) -> Path:
        """
        Generate a report in the specified format.

        Args:
            name: Report name
            sources: List of data source names
            format: Output format (pdf, excel, csv, html)
            options: Additional report options

        Returns:
            Path to generated report file
        """
        if options is None:
            options = {}

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{name.replace(' ', '_')}_{timestamp}"

        logger.info(f"Generating {format} report: {name}")

        if format == 'pdf':
            return self._generate_pdf(filename, sources, options)
        elif format == 'excel':
            return self._generate_excel(filename, sources, options)
        elif format == 'csv':
            return self._generate_csv(filename, sources, options)
        elif format == 'html':
            return self._generate_html(filename, sources, options)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _generate_pdf(self, filename: str, sources: List[str], options: Dict) -> Path:
        """Generate PDF report."""
        output_path = self.output_dir / f"{filename}.pdf"

        # Create PDF document
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )

        # Container for the 'Flowable' objects
        elements = []

        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor(Config.PRIMARY_COLOR),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        # Title
        header_text = options.get('header_text', Config.COMPANY_NAME)
        elements.append(Paragraph(header_text, title_style))
        elements.append(Spacer(1, 12))

        # Report metadata
        meta_style = styles['Normal']
        elements.append(Paragraph(f"<b>Report Name:</b> {filename}", meta_style))
        elements.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", meta_style))
        elements.append(Spacer(1, 20))

        # Executive Summary (if enabled)
        if options.get('include_summary', True):
            elements.append(Paragraph("Executive Summary", styles['Heading2']))
            elements.append(Paragraph(
                "This report provides comprehensive analysis of the selected data sources. "
                "Key metrics and trends are highlighted below.",
                styles['Normal']
            ))
            elements.append(Spacer(1, 20))

        # Data Tables (if enabled)
        if options.get('include_tables', True) and sources:
            elements.append(Paragraph("Data Overview", styles['Heading2']))
            elements.append(Spacer(1, 12))

            # Create sample data table
            data = [
                ['Metric', 'Value', 'Change'],
                ['Total Records', '1,234', '+12%'],
                ['Average Value', '$5,678', '+8%'],
                ['Processing Time', '2.3s', '-15%'],
            ]

            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(Config.PRIMARY_COLOR)),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            elements.append(table)
            elements.append(Spacer(1, 20))

        # Footer
        footer_text = options.get('footer_text', 'Confidential')
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(footer_text, footer_style))

        # Build PDF
        doc.build(elements)

        logger.info(f"PDF report generated: {output_path}")
        return output_path

    def _generate_excel(self, filename: str, sources: List[str], options: Dict) -> Path:
        """Generate Excel report."""
        output_path = self.output_dir / f"{filename}.xlsx"

        # Create Excel writer
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Summary sheet
            summary_data = {
                'Report Name': [filename],
                'Generated': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                'Data Sources': [', '.join(sources) if sources else 'Sample Data'],
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)

            # Sample data sheet
            sample_data = pd.DataFrame({
                'Date': pd.date_range(start='2024-01-01', periods=10, freq='D'),
                'Metric A': [100, 105, 103, 108, 112, 115, 118, 120, 125, 130],
                'Metric B': [50, 52, 51, 53, 55, 54, 56, 58, 60, 62],
                'Metric C': [75, 78, 76, 80, 82, 85, 83, 88, 90, 92],
            })
            sample_data.to_excel(writer, sheet_name='Data', index=False)

        logger.info(f"Excel report generated: {output_path}")
        return output_path

    def _generate_csv(self, filename: str, sources: List[str], options: Dict) -> Path:
        """Generate CSV report."""
        output_path = self.output_dir / f"{filename}.csv"

        # Sample data
        sample_data = pd.DataFrame({
            'Date': pd.date_range(start='2024-01-01', periods=10, freq='D'),
            'Metric A': [100, 105, 103, 108, 112, 115, 118, 120, 125, 130],
            'Metric B': [50, 52, 51, 53, 55, 54, 56, 58, 60, 62],
            'Metric C': [75, 78, 76, 80, 82, 85, 83, 88, 90, 92],
        })

        sample_data.to_csv(output_path, index=False)

        logger.info(f"CSV report generated: {output_path}")
        return output_path

    def _generate_html(self, filename: str, sources: List[str], options: Dict) -> Path:
        """Generate interactive HTML report."""
        output_path = self.output_dir / f"{filename}.html"

        # Create sample chart
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=list(range(10)),
            y=[100, 105, 103, 108, 112, 115, 118, 120, 125, 130],
            mode='lines+markers',
            name='Metric A',
            line=dict(color=Config.PRIMARY_COLOR)
        ))

        fig.update_layout(
            title='Sample Report Chart',
            xaxis_title='Time Period',
            yaxis_title='Value',
            template='plotly_white'
        )

        # Create HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{filename}</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .header {{
                    background: linear-gradient(90deg, {Config.PRIMARY_COLOR} 0%, {Config.SECONDARY_COLOR} 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px;
                    margin-bottom: 30px;
                }}
                .header h1 {{
                    margin: 0;
                }}
                .section {{
                    background: white;
                    padding: 20px;
                    border-radius: 10px;
                    margin-bottom: 20px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .footer {{
                    text-align: center;
                    color: #666;
                    padding: 20px;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{options.get('header_text', Config.COMPANY_NAME)}</h1>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>

            <div class="section">
                <h2>Executive Summary</h2>
                <p>This interactive report provides comprehensive analysis of the selected data sources.</p>
            </div>

            <div class="section">
                <h2>Key Metrics</h2>
                {fig.to_html(include_plotlyjs=False, div_id='chart')}
            </div>

            <div class="footer">
                <p>{options.get('footer_text', 'Confidential')}</p>
                <p>Powered by {Config.COMPANY_NAME}</p>
            </div>
        </body>
        </html>
        """

        with open(output_path, 'w') as f:
            f.write(html_content)

        logger.info(f"HTML report generated: {output_path}")
        return output_path

    def create_chart(self, data: pd.DataFrame, chart_type: str = 'bar', **kwargs) -> go.Figure:
        """
        Create a chart from data.

        Args:
            data: DataFrame containing chart data
            chart_type: Type of chart (bar, line, pie, scatter, area)
            **kwargs: Additional chart options

        Returns:
            Plotly figure object
        """
        if chart_type == 'bar':
            fig = px.bar(data, **kwargs)
        elif chart_type == 'line':
            fig = px.line(data, **kwargs)
        elif chart_type == 'pie':
            fig = px.pie(data, **kwargs)
        elif chart_type == 'scatter':
            fig = px.scatter(data, **kwargs)
        elif chart_type == 'area':
            fig = px.area(data, **kwargs)
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")

        # Apply branding
        fig.update_layout(
            template='plotly_white',
            font=dict(family="Arial"),
            colorway=[Config.PRIMARY_COLOR, Config.SECONDARY_COLOR]
        )

        return fig
