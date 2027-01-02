
class MetricsCalculator:
    def __init__(self): self.true_positives=0; self.false_positives=0; self.false_negatives=0; self.true_negatives=0
    def update(self, predicted_labels, true_labels):
        self.true_positives=self.false_positives=self.false_negatives=self.true_negatives=0
        for p,t in zip(predicted_labels,true_labels):
            if p==1 and t==1: self.true_positives+=1
            elif p==1 and t==0: self.false_positives+=1
            elif p==0 and t==1: self.false_negatives+=1
            else: self.true_negatives+=1
    def precision(self, predicted_labels, true_labels):
        self.update(predicted_labels,true_labels)
        return self.true_positives/(self.true_positives+self.false_positives) if (self.true_positives+self.false_positives) else 0.0
    def recall(self, predicted_labels, true_labels):
        self.update(predicted_labels,true_labels)
        return self.true_positives/(self.true_positives+self.false_negatives) if (self.true_positives+self.false_negatives) else 0.0
    def f1_score(self, predicted_labels, true_labels):
        p=self.precision(predicted_labels,true_labels); r=self.recall(predicted_labels,true_labels)
        return 2*p*r/(p+r) if p+r else 0.0
    def accuracy(self, predicted_labels, true_labels):
        self.update(predicted_labels,true_labels)
        return (self.true_positives+self.true_negatives)/len(true_labels) if true_labels else 0.0
