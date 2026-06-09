




def check_platform_availability(show_title: str) -> dict:
    """
    A mock function for checking the availability of a series on streaming services.
    Simulates an external database (e.g., the JustWatch API).
    """
    title_clean = show_title.lower().strip().replace("'", "").replace(":", "")

    # Our mock TV series database
    db = {
        "true detective": ["HBO"],
        "sherlock": ["Netflix", "HBO"],
        "black mirror": ["Netflix"],
        "severance": ["Apple TV"],  # The user has no subscription
        "mindhunter": ["Netflix"],
        "stranger things": ["Netflix"],
        "westworld": ["HBO"],
        "the boys": ["Prime Video"],  # The user has no subscription
        "chernobyl": ["HBO"],
        "love, death & robots": ["Netflix"]
    }

    #We're looking for a match. If the show is unfamiliar, let it default to Netflix.
    platforms = db.get(title_clean, ["Netflix"])

    return {
        "show": show_title,
        "available_on": platforms
    }