"""Pure Python recommendation logic; easy to test independently."""


def normalize_name(value: str) -> str:
    """Normalize whitespace and case but keep Vietnamese accents."""
    return " ".join(value.strip().casefold().split())


def rank_recipes(recipes: list[dict], available: list[str]) -> list[dict]:
    """Rank recipes by ingredient-name overlap (not cooking feasibility)."""
    available_set = {normalize_name(name) for name in available if normalize_name(name)}
    ranked = []
    for recipe in recipes:
        needed = {normalize_name(name) for name in recipe["ingredients"]}
        if not needed:
            continue
        matched = sorted(needed & available_set)
        if not matched:
            continue
        missing = sorted(needed - available_set)
        ranked.append({
            "id": recipe["id"],
            "name": recipe["name"],
            "match_percentage": round(100 * len(matched) / len(needed), 2),
            "matched_ingredients": matched,
            "missing_ingredients": missing,
            "has_all_ingredients": not missing,
        })
    ranked.sort(key=lambda r: (-r["match_percentage"], len(r["missing_ingredients"]), r["name"], r["id"]))
    return ranked
