
SHARPS=["A","A#","B","C","C#","D","D#","E","F","F#","G","G#"]
FLATS=["A","Bb","B","C","Db","D","Eb","E","F","Gb","G","Ab"]
class Scale:
    def __init__(self, tonic):
        self.tonic=tonic.upper() if tonic.upper()!="F#" and tonic.upper()!="B#" else tonic.upper()
        # normalize tonic representation: keep as given uppercased, but # stays, b lower? Input like "F#" or "Bb" ?
        self.tonic_orig=tonic
        self._tonic=tonic.upper() if not tonic.endswith('b') else tonic[:-1].upper()+'b'
        # determine sharp vs flat: flat tonics: F, Bb, Eb, Ab, Db, Gb, Db? and minor? For chromatic, use: if tonic in flat list -> flats else sharps. Also tonic 'F' -> flats? Check: F major uses flats? In chromatic test, F -> flats? Many solutions: if tonic in ["F","Bb","Eb","Ab","Db","Gb","Fb"] use flats.
        flat_tonics={"F","Bb","Eb","Ab","Db","Gb","Fb"}
        self.use_flats = self._tonic in flat_tonics or (self._tonic.endswith('b'))
    def chromatic(self):
        base=FLATS if self.use_flats else SHARPS
        # find index by pitch class: map tonic to base element
        # Normalize tonic pitch: find equivalent in base (e.g. tonic "F#" in flats -> Gb)
        # Build pitch map using semitone offsets from A
        def pitch(name):
            # parse
            base_letter=name[0].upper()
            offset={"A":0,"B":2,"C":3,"D":5,"E":7,"F":8,"G":10}[base_letter]
            if name.endswith('#'): offset+=1
            if name.endswith('b'): offset-=1
            return offset%12
        idx=pitch(self._tonic)
        # base list starting at A pitch 0; find position
        start=next(i for i,n in enumerate(base) if pitch(n)==idx)
        return base[start:]+base[:start]
    def interval(self, intervals):
        # Use chromatic scale of tonic to step
        chrom=self.chromatic()
        # map note names to positions in chrom (tonic at 0)
        steps={'M':2,'m':1,'A':3,'d':1}  # d? augmented? Actually 'A' =3 semitones, 'd'? Not needed
        # interval chars: M=2, m=1, A=3
        result=[chrom[0]]
        pos=0
        for iv in intervals:
            pos+= {'M':2,'m':1,'A':3}.get(iv,1)
            result.append(chrom[pos%12])
        return result
