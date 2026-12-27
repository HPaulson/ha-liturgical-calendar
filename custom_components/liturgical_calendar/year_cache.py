"""Bound the calendar cache while keeping the live year available."""


def retain_years(years, current_year, limit=3):
    """Keep the current year and the most recently accessed other years."""
    current = str(current_year)
    recent = [key for key in reversed(years) if key != current]
    keep = set(recent[:max(0, limit - (current in years))])
    if current in years:
        keep.add(current)
    return {key: value for key, value in years.items() if key in keep}
