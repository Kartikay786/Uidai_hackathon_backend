def apply_filters(
    df,
    start_date=None,
    end_date=None,
    state=None,
    district=None
):
    filtered = df.copy()

    if start_date:
        filtered = filtered[filtered["month"] >= start_date]

    if end_date:
        filtered = filtered[filtered["month"] <= end_date]

    if state and state != "All":
        filtered = filtered[filtered["state"] == state]

    if district and district != "All":
        filtered = filtered[filtered["district"] == district]

    return filtered
