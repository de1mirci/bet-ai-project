from flask import Blueprint, request, jsonify

from app.extensions import db
from app.models.team import Team

teams_bp = Blueprint("teams", __name__)


@teams_bp.get("/")
def list_teams():
    teams = Team.query.order_by(Team.name.asc()).all()
    return jsonify([t.to_dict() for t in teams])


@teams_bp.post("/")
def create_team():
    data = request.get_json() or {}
    if not data.get("name"):
        return jsonify({"error": "'name' alanı zorunludur"}), 400

    team = Team(
        name=data["name"],
        short_code=data.get("short_code"),
        country=data.get("country"),
        league=data.get("league"),
        founded_year=data.get("founded_year"),
        logo_url=data.get("logo_url"),
    )
    db.session.add(team)
    db.session.commit()
    return jsonify(team.to_dict()), 201


@teams_bp.get("/<int:team_id>")
def get_team(team_id):
    team = Team.query.get_or_404(team_id)
    return jsonify(team.to_dict())


@teams_bp.put("/<int:team_id>")
def update_team(team_id):
    team = Team.query.get_or_404(team_id)
    data = request.get_json() or {}

    for field in ["name", "short_code", "country", "league", "founded_year", "logo_url"]:
        if field in data:
            setattr(team, field, data[field])

    db.session.commit()
    return jsonify(team.to_dict())


@teams_bp.delete("/<int:team_id>")
def delete_team(team_id):
    team = Team.query.get_or_404(team_id)
    db.session.delete(team)
    db.session.commit()
    return jsonify({"message": "Takım silindi"}), 200
