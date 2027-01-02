class MetricsCalculator:
    """Binary classification counts and quality metrics."""

    def __init__(self):
        self.true_positives = 0
        self.false_positives = 0
        self.false_negatives = 0
        self.true_negatives = 0

    def update(self, predicted_labels, true_labels):
        for predicted, actual in zip(predicted_labels, true_labels):
            if predicted == 1 and actual == 1:
                self.true_positives += 1
            elif predicted == 1 and actual == 0:
                self.false_positives += 1
            elif predicted == 0 and actual == 1:
                self.false_negatives += 1
            else:
                self.true_negatives += 1

    def _counts(self, predicted_labels, true_labels):
        tp = sum(p == 1 and t == 1 for p, t in zip(predicted_labels, true_labels))
        fp = sum(p == 1 and t == 0 for p, t in zip(predicted_labels, true_labels))
        fn = sum(p == 0 and t == 1 for p, t in zip(predicted_labels, true_labels))
        tn = sum(p == 0 and t == 0 for p, t in zip(predicted_labels, true_labels))
        self.true_positives, self.false_positives, self.false_negatives, self.true_negatives = tp, fp, fn, tn
        return tp, fp, fn, tn

    def precision(self, predicted_labels, true_labels):
        tp, fp, _, _ = self._counts(predicted_labels, true_labels)
        return tp / (tp + fp) if tp + fp else 0.0

    def recall(self, predicted_labels, true_labels):
        tp, _, fn, _ = self._counts(predicted_labels, true_labels)
        return tp / (tp + fn) if tp + fn else 0.0

    def f1_score(self, predicted_labels, true_labels):
        precision = self.precision(predicted_labels, true_labels)
        recall = self.recall(predicted_labels, true_labels)
        return 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    def accuracy(self, predicted_labels, true_labels):
        tp, _, _, tn = self._counts(predicted_labels, true_labels)
        total = len(predicted_labels)
        return (tp + tn) / total if total else 0.0
