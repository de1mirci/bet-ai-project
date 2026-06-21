from datetime import datetime

from app.extensions import db


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey("matches.id"), nullable=False)

    model_name = db.Column(db.String(80), nullable=False)     # örn: "xgboost_v1", "poisson_baseline"
    model_version = db.Column(db.String(20), nullable=True)

    # Olasılıklar (0-1 arası), ideal olarak toplamları ~1 olmalı
    home_win_probability = db.Column(db.Float, nullable=False)
    draw_probability = db.Column(db.Float, nullable=False)
    away_win_probability = db.Column(db.Float, nullable=False)

    predicted_home_score = db.Column(db.Float, nullable=True)
    predicted_away_score = db.Column(db.Float, nullable=True)

    confidence_score = db.Column(db.Float, nullable=True)     # modelin kendi güven skoru (opsiyonel)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    match = db.relationship("Match", back_populates="predictions")

    def to_dict(self):
        return {
            "id": self.id,
            "match_id": self.match_id,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "home_win_probability": self.home_win_probability,
            "draw_probability": self.draw_probability,
            "away_win_probability": self.away_win_probability,
            "predicted_home_score": self.predicted_home_score,
            "predicted_away_score": self.predicted_away_score,
            "confidence_score": self.confidence_score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f"<Prediction match={self.match_id} model={self.model_name}>"
