from datetime import datetime

from flask import Blueprint, request, jsonify

from app.extensions import db
from app.models.match import Match

matches_bp = Blueprint("matches", __name__)


@matches_bp.get("/")
def list_matches():
    query = Match.query

    league = request.args.get("league")
    status = request.args.get("status")
    team_id = request.args.get("team_id", type=int)

    if league:
        query = query.filter(Match.league == league)
    if status:
        query = query.filter(Match.status == status)
    if team_id:
        query = query.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
        )

    matches = query.order_by(Match.match_date.desc()).all()
    return jsonify([m.to_dict() for m in matches])


@matches_bp.post("/")
def create_match():
    data = request.get_json() or {}
    required = ["home_team_id", "away_team_id", "match_date"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Eksik alanlar: {', '.join(missing)}"}), 400

    try:
        match_date = datetime.fromisoformat(data["match_date"])
    except ValueError:
        return jsonify({"error": "match_date ISO formatında olmalı, örn: 2026-08-15T19:00:00"}), 400

    match = Match(
        home_team_id=data["home_team_id"],
        away_team_id=data["away_team_id"],
        league=data.get("league"),
        season=data.get("season"),
        match_date=match_date,
        status=data.get("status", "scheduled"),
    )
    db.session.add(match)
    db.session.commit()
    return jsonify(match.to_dict()), 201


@matches_bp.get("/<int:match_id>")
def get_match(match_id):
    match = Match.query.get_or_404(match_id)
    return jsonify(match.to_dict())


@matches_bp.put("/<int:match_id>")
def update_match(match_id):
    match = Match.query.get_or_404(match_id)
    data = request.get_json() or {}

    if "match_date" in data:
        data["match_date"] = datetime.fromisoformat(data["match_date"])

    for field in ["league", "season", "match_date", "status", "home_score", "away_score"]:
        if field in data:
            setattr(match, field, data[field])

    db.session.commit()
    return jsonify(match.to_dict())


@matches_bp.delete("/<int:match_id>")
def delete_match(match_id):
    match = Match.query.get_or_404(match_id)
    db.session.delete(match)
    db.session.commit()
    return jsonify({"message": "Maç silindi"}), 200
