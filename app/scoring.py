def get_final_score(quality_score, metadata_score, relevance_score):
    """
    Calculates the final weighted score. Weights are rebalanced to prioritize
    relevance and quality over metadata.
    """
    # Rebalanced weights to prioritize relevance and visual quality
    relevance_weight = 0.40
    quality_weight = 0.35
    metadata_weight = 0.25

    total_score = (
        quality_score * quality_weight +
        metadata_score * metadata_weight +
        relevance_score * relevance_weight
    )
    return min(100, total_score)

def get_decision(final_score, relevance_score, quality_score):
    """
    Makes a decision using a smart, multi-condition logic instead of a single
    rigid threshold.
    """
    if relevance_score >= 70 and quality_score >= 55:
        return "Auto Approved"
    elif final_score >= 65:
        return "Auto Approved"
    elif relevance_score >= 60:
        return "Likely Approved (Low Confidence)"
    else:
        return "Manual Review"
