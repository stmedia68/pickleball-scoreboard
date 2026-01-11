from flask import render_template
import io
import openpyxl
import logging

# Try to import WeasyPrint, handle missing GTK3 on Windows
try:
    from weasyprint import HTML
    HAS_WEASYPRINT = True
except OSError:
    HAS_WEASYPRINT = False
    logging.warning("WeasyPrint / GTK3 not found. PDF export will be disabled.")

def generate_pdf_report(match):
    """
    Generates a PDF byte stream for a given Match object.
    """
    if not HAS_WEASYPRINT:
        return None
        
    html_content = render_template('pdf_report.html', match=match)
    pdf_file = io.BytesIO()
    HTML(string=html_content).write_pdf(target=pdf_file)
    pdf_file.seek(0)
    return pdf_file

def parse_excel_match_data(file_stream):
    """
    Parses an uploaded Excel file to extract match data.
    Assumes Row 1 is header, Row 2 is data.
    Cols: Team A, Team B, Target Score (optional)
    """
    wb = openpyxl.load_workbook(file_stream)
    sheet = wb.active
    
    # Get values from second row (simplest implementation)
    # If users want a list of matches, we'd return a list.
    # For now, just returning the first match found.
    
    team_a = sheet.cell(row=2, column=1).value or "Team A"
    team_b = sheet.cell(row=2, column=2).value or "Team B"
    target_score = sheet.cell(row=2, column=3).value
    
    return {
        "teamA": str(team_a),
        "teamB": str(team_b),
        "targetScore": int(target_score) if target_score else 11
    }
