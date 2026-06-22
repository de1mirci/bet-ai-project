from datetime import datetime

from app.extensions import db


class Match(db.Model):
    __tablename__ = "matches"

    id = db.Column(db.Integer, primary_key=True)

    home_team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)
    away_team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False)

    league = db.Column(db.String(120), nullable=True)
    season = db.Column(db.String(20), nullable=True)        # örn: "2025-2026"
    match_date = db.Column(db.DateTime, nullable=False)

    # scheduled | live | finished | postponed
    status = db.Column(db.String(20), default="scheduled", nullable=False)

    home_score = db.Column(db.Integer, nullable=True)
    away_score = db.Column(db.Integer, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # İlişkiler
    home_team = db.relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team = db.relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")

    predictions = db.relationship(
        "Prediction",
        back_populates="match",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "home_team_id": self.home_team_id,
            "away_team_id": self.away_team_id,
            "home_team": self.home_team.name if self.home_team else None,
            "away_team": self.away_team.name if self.away_team else None,
            "league": self.league,
            "season": self.season,
            "match_date": self.match_date.isoformat() if self.match_date else None,
            "status": self.status,
            "home_score": self.home_score,
            "away_score": self.away_score,
        }

    def __repr__(self):
        return f"<Match {self.home_team_id} vs {self.away_team_id} @ {self.match_date}>"
