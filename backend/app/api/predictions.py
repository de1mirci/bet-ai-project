from flask import Blueprint, request, jsonify

from app.extensions import db
from app.models.prediction import Prediction

predictions_bp = Blueprint("predictions", __name__)


@predictions_bp.get("/")
def list_predictions():
    match_id = request.args.get("match_id", type=int)
    query = Prediction.query
    if match_id:
        query = query.filter(Prediction.match_id == match_id)

    predictions = query.order_by(Prediction.created_at.desc()).all()
    return jsonify([p.to_dict() for p in predictions])


@predictions_bp.post("/")
def create_prediction():
    """
    AI/Analiz çekirdeği (ai-core) bu endpoint'e POST atarak ürettiği
    tahminleri veritabanına yazacak.
    """
    data = request.get_json() or {}
    required = [
        "match_id",
        "model_name",
        "home_win_probability",
        "draw_probability",
        "away_win_probability",
    ]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Eksik alanlar: {', '.join(missing)}"}), 400

    prediction = Prediction(
        match_id=data["match_id"],
        model_name=data["model_name"],
        model_version=data.get("model_version"),
        home_win_probability=data["home_win_probability"],
        draw_probability=data["draw_probability"],
        away_win_probability=data["away_win_probability"],
        predicted_home_score=data.get("predicted_home_score"),
        predicted_away_score=data.get("predicted_away_score"),
        confidence_score=data.get("confidence_score"),
    )
    db.session.add(prediction)
    db.session.commit()
    return jsonify(prediction.to_dict()), 201


@predictions_bp.get("/<int:prediction_id>")
def get_prediction(prediction_id):
    prediction = Prediction.query.get_or_404(prediction_id)
    return jsonify(prediction.to_dict())
