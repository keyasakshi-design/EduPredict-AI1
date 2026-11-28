def predict_student(marks):
    """
    Simple baseline prediction for the project demo.
    It combines the six academic inputs into an estimated score out of 100.
    Replace this baseline with a model trained on genuine historical student data
    before making real educational decisions.
    """
    weights = {
        "previous_marks": 0.15,
        "internal1": 0.10,
        "internal2": 0.10,
        "assignments": 0.10,
        "project": 0.10,
        "prelims": 0.45,
    }
    score = sum(float(marks.get(k, 0)) * w for k, w in weights.items())
    return round(max(0, min(100, score)), 1)
