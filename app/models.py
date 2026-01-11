from . import db
from flask_login import UserMixin
from datetime import datetime
import json

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    social_id = db.Column(db.String(100), unique=True, nullable=True) # For OAuth
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # Nullable for guest games
    date = db.Column(db.DateTime, default=datetime.utcnow)
    
    team_a_name = db.Column(db.String(100), default="Team A")
    team_b_name = db.Column(db.String(100), default="Team B")
    
    score_a = db.Column(db.Integer, default=0)
    score_b = db.Column(db.Integer, default=0)
    
    sets_won_a = db.Column(db.Integer, default=0)
    sets_won_b = db.Column(db.Integer, default=0)
    
    # Storing match config (e.g., {"target_score": 11, "mode": "side_out"})
    config = db.Column(db.Text, default='{}') 
    
    is_finished = db.Column(db.Boolean, default=False)
    
    # Store detailed history if needed for PDF/Replay
    history_log = db.Column(db.Text, default='[]') 

    def set_config(self, config_dict):
        self.config = json.dumps(config_dict)

    def get_config(self):
        return json.loads(self.config)
