class MetricsCalculator:
    def __init__(self): self.true_positives=0; self.false_positives=0; self.false_negatives=0; self.true_negatives=0
    def update(self, predicted_labels, true_labels):
        for p,t in zip(predicted_labels,true_labels):
            if p==1 and t==1: self.true_positives+=1
            elif p==1 and t==0: self.false_positives+=1
            elif p==0 and t==1: self.false_negatives+=1
            else: self.true_negatives+=1
    def precision(self, predicted_labels, true_labels):
        tp=sum(1 for p,t in zip(predicted_labels,true_labels) if p==1 and t==1); fp=sum(1 for p,t in zip(predicted_labels,true_labels) if p==1 and t==0)
        return tp/(tp+fp) if tp+fp else 0.0
    def recall(self, predicted_labels, true_labels):
        tp=sum(1 for p,t in zip(predicted_labels,true_labels) if p==1 and t==1); fn=sum(1 for p,t in zip(predicted_labels,true_labels) if p==0 and t==1)
        return tp/(tp+fn) if tp+fn else 0.0
    def f1_score(self, predicted_labels, true_labels):
        p=self.precision(predicted_labels,true_labels); r=self.recall(predicted_labels,true_labels)
        return 2*p*r/(p+r) if p+r else 0.0
    def accuracy(self, predicted_labels, true_labels):
        return sum(1 for p,t in zip(predicted_labels,true_labels) if p==t)/len(predicted_labels) if predicted_labels else 0.0
