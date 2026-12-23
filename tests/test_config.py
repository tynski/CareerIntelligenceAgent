from agent.config import load_scoring_config


def test_rubric_requires_evidence(tmp_path):
    profile = tmp_path / "profile.yaml"
    config = tmp_path / "config.yaml"
    defaults = load_scoring_config(config, profile)
    assert defaults["experience_years"] is None
    assert defaults["primary_stack"] == defaults["target_roles"] == ""

    profile.write_text("candidate: {experience_years: 2}\ntargets: {roles: [Design, QA]}")
    rubric = load_scoring_config(config, profile)
    assert rubric["experience_years"] == 2
    assert rubric["target_roles"] == "Design, QA"

    config.write_text(
        "scoring: {experience_years: 0, target_roles: [Testing], primary_stack: [Lua, Go]}"
    )
    rubric = load_scoring_config(config, profile)
    assert rubric["experience_years"] == 0
    assert rubric["target_roles"] == "Testing"
    assert rubric["primary_stack"] == "Lua, Go"
