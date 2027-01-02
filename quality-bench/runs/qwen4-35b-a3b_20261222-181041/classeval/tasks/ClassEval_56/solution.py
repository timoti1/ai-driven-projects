class MetricsCalculator:
    """
    The class calculates precision, recall, F1 score, and accuracy based on predicted and true labels.
    """

    def __init__(self):
        """
        Initialize the number of all four samples to 0.
        """
        self.true_positives = 0
        self.false_positives = 0
        self.false_negatives = 0
        self.true_negatives = 0

    def update(self, predicted_labels, true_labels):
        """
        Update the number of all four samples.
        """
        for p, t in zip(predicted_labels, true_labels):
            if p == 1 and t == 1:
                self.true_positives += 1
            elif p == 1 and t == 0:
                self.false_positives += 1
            elif p == 0 and t == 1:
                self.false_negatives += 1
            else:
                self.true_negatives += 1

    def precision(self, predicted_labels, true_labels):
        """
        Calculate precision.
        """
        tp = sum(1 for p, t in zip(predicted_labels, true_labels) if p == 1 and t == 1)
        fp = sum(1 for p, t in zip(predicted_labels, true_labels) if p == 1 and t == 0)
        if tp + fp == 0:
            return 0.0
        return tp / (tp + fp)

    def recall(self, predicted_labels, true_labels):
        """
        Calculate recall.
        """
        tp = sum(1 for p, t in zip(predicted_labels, true_labels) if p == 1 and t == 1)
        fn = sum(1 for p, t in zip(predicted_labels, true_labels) if p == 0 and t == 1)
        if tp + fn == 0:
            return 0.0
        return tp / (tp + fn)

    def f1_score(self, predicted_labels, true_labels):
        """
        Calculate f1 score, the harmonic mean of precision and recall.
        """
        p = self.precision(predicted_labels, true_labels)
        r = self.recall(predicted_labels, true_labels)
        if p + r == 0:
            return 0.0
        return 2 * p * r / (p + r)

    def accuracy(self, predicted_labels, true_labels):
        """
        Calculate accuracy.
        """
        if not predicted_labels:
            return 0.0
        correct = sum(1 for p, t in zip(predicted_labels, true_labels) if p == t)
        return correct / len(predicted_labels)