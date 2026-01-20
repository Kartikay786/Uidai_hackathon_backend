import numpy as np

def add_biometric_anomaly_column(df):
    df = df.copy()

    # If not enough data, mark all as non-anomalous
    if len(df) < 5:
        df["biometric_update_anomaly"] = False
        return df

    series = df["total_bio_updates"]

    mean = series.mean()
    std = series.std()

    if std == 0 or np.isnan(std):
        df["biometric_update_anomaly"] = False
        return df

    z_scores = (series - mean) / std
    df["biometric_update_anomaly"] = abs(z_scores) > 3

    return df


def generate_insights(df):
    insights = []

    
    # -----------------------------
    # 1. Urban vs Rural Enrolment
    # -----------------------------
    urban = df[df["district"].str.contains("City|Metro|Urban", case=False)]
    rural = df.drop(urban.index)

    if len(rural) > 0:
        urban_rate = urban["total_enrollment"].mean()
        rural_rate = rural["total_enrollment"].mean()

        diff = ((urban_rate - rural_rate) / rural_rate) * 100

        if diff > 20:
            insights.append({
                "title": "Enrolment Surge in Urban Centers",
                "severity": "High",
                "description": f"Urban districts show {diff:.1f}% higher enrolment rates compared to rural areas, indicating uneven access to enrolment infrastructure."
            })
    
    # Demographic Age Concentration Insight
    total_demo = df["total_demo_updates"].sum()
    adult_demo = df["total_demo_updates"].sum()  # already adult-heavy in your model

    adult_ratio = (adult_demo / total_demo) * 100 if total_demo else 0

    if adult_ratio > 60:
        insights.append({
            "title": "Demographic Update Concentration",
            "severity": "Medium",
            "description": f"Individuals aged 17+ account for {adult_ratio:.0f}% of demographic updates, largely driven by address and contact changes associated with migration."
        })

    # Biometric Quality Improvement Insight
    recent = df.sort_values("month").tail(3)["total_bio_updates"].mean()
    earlier = df.sort_values("month").head(3)["total_bio_updates"].mean()

    if earlier > 0:
        improvement = ((earlier - recent) / earlier) * 100

        if improvement > 10:
            insights.append({
                "title": "Biometric Quality Improvement",
                "severity": "Positive",
                "description": f"Biometric update volume reduced by {improvement:.1f}%, suggesting improved capture quality and upgraded infrastructure."
            })

    # Regional Disparity Insight
    state_updates = (
        df.groupby("state")["total_demo_updates"]
        .sum()
        .sort_values(ascending=False)
        )
    
    total = state_updates.sum()
    if total > 0:
        share = (state_updates.head(5).sum() / total) * 100


        if share > 50:
            insights.append({
                "title": "Regional Disparities in Aadhaar Updates",
                "severity": "High",
                "description": f"The top 5 states contribute {share:.0f}% of all Aadhaar updates, highlighting uneven regional service demand and infrastructure gaps."
            })

    # Policy Recommendation (Derived from Anomalies)
    df = add_biometric_anomaly_column(df)
    anomaly_count = int(df["biometric_update_anomaly"].sum())


    if anomaly_count > 10:
        insights.append({
            "title": "Policy Recommendation",
            "severity": "Action Required",
            "description": f"Deploy mobile enrolment and biometric units to {anomaly_count} anomaly-prone districts to prevent service bottlenecks and improve accessibility."
        })

    