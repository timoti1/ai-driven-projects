
import re
def translate(text):
    def word(w):
        if w.startswith('xr') or w.startswith('yt') or w[0] in 'aeiou': return w+'ay'
        # qu after consonants or start
        m=re.match(r'^([^aeiou]*qu)', w)
        if m: return w[len(m.group(1)):] + m.group(1) + 'ay'
        m=re.match(r'^([^aeiou]*y)(?=[^aeiou])', w)  # consonants before y not at start? Actually rule 4: consonants followed by y, if y not first?
        # handle: leading consonants then y (where y not first char, and following char exists? examples my, rhythm)
        m2=re.match(r'^([^aeiou]+)(y.*)$', w)
        if m2 and len(m2.group(1))>=1 and m2.group(1) not in ('',):
            # only if y is not first and the consonant run is before y - but this also matches normal consonant+y where y is vowel-like? For "my", works. For "rhythm" works.
            # But need ensure not just one consonant + y as vowel? In pig latin, y after consonants is treated as vowel, so move preceding consonants.
            return m2.group(2) + m2.group(1) + 'ay'
        # general: leading consonants
        m=re.match(r'^([^aeiou]+)(.*)$', w)
        if m: return m.group(2)+m.group(1)+'ay'
        return w+'ay'
    return ' '.join(word(w) for w in text.split())
