from datetime import datetime

from app.extensions import db


class Team(db.Model):
    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    short_code = db.Column(db.String(10), nullable=True)   # örn: "GS", "FB", "BJK"
    country = db.Column(db.String(80), nullable=True)
    league = db.Column(db.String(120), nullable=True)
    founded_year = db.Column(db.Integer, nullable=True)
    logo_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # İlişkiler: bir takım hem ev sahibi hem misafir olarak maçlarda yer alabilir
    home_matches = db.relationship(
        "Match",
        foreign_keys="Match.home_team_id",
        back_populates="home_team",
        lazy="dynamic",
    )
    away_matches = db.relationship(
        "Match",
        foreign_keys="Match.away_team_id",
        back_populates="away_team",
        lazy="dynamic",
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "short_code": self.short_code,
            "country": self.country,
            "league": self.league,
            "founded_year": self.founded_year,
            "logo_url": self.logo_url,
        }

    def __repr__(self):
        return f"<Team {self.name}>"
