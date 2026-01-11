from flask import Blueprint, render_template, request, jsonify, current_app, send_file
from flask_login import current_user, login_required
from .models import Match, db
from .utils import generate_pdf_report, parse_excel_match_data
from datetime import datetime
import json

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/scoreboard')
def scoreboard():
    return render_template('scoreboard.html')

@bp.route('/history')
@login_required # Requires user to be logged in
def history():
    matches = Match.query.filter_by(user_id=current_user.id).order_by(Match.date.desc()).all()
    return render_template('history.html', matches=matches)

@bp.route('/api/save_match', methods=['POST'])
def save_match():
    data = request.json
    try:
        match = Match()
        if current_user.is_authenticated:
            match.user_id = current_user.id
        
        match.team_a_name = data.get('teamA', 'Team A')
        match.team_b_name = data.get('teamB', 'Team B')
        match.score_a = data.get('scoreA', 0)
        match.score_b = data.get('scoreB', 0)
        match.sets_won_a = data.get('setsA', 0)
        match.sets_won_b = data.get('setsB', 0)
        match.is_finished = data.get('isFinished', False)
        
        match.set_config({
            'mode': data.get('mode', 'side_out'),
            'targetScore': data.get('targetScore', 11)
        })
        
        match.history_log = json.dumps(data.get('history', []))
        match.date = datetime.utcnow()

        db.session.add(match)
        db.session.commit()
        
        return jsonify({"status": "success", "match_id": match.id})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

@bp.route('/export/pdf/<int:match_id>')
def export_pdf(match_id):
    match = Match.query.get_or_404(match_id)
    pdf_file = generate_pdf_report(match)
    
    if pdf_file is None:
        return "PDF Export is disabled on this server (Missing libraries: GTK3/WeasyPrint). Please deploy to Linux/Docker for full functionality.", 501
        
    return send_file(
        pdf_file,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'match_report_{match.id}.pdf'
    )

@bp.route('/api/upload_excel', methods=['POST'])
def upload_excel():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No file selected"}), 400
        
    try:
        data = parse_excel_match_data(file)
        return jsonify({"status": "success", "data": data})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
