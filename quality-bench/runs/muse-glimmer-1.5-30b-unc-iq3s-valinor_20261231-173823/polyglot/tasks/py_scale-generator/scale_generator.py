class Scale:
    def __init__(self,tonic):
        self.tonic=tonic
        self.chromatic_notes=["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
        self.flat_notes=["C","Db","D","Eb","E","F","Gb","G","Ab","A","Bb","B"]
        self._tonic_norm=tonic
    def chromatic(self):
        base=self.chromatic_notes if self.tonic in self.chromatic_notes else self.flat_notes
        idx=base.index(self.tonic)
        return [base[(idx+i)%12] for i in range(12)]
    def interval(self,intervals):
        chrom=self.chromatic()
        out=[self.tonic]
        for step in intervals:
            idx=chrom.index(out[-1])
            out.append(chrom[(idx+int(step))%12])
        return out
