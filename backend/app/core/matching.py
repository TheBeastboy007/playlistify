import re
from difflib import SequenceMatcher
from dataclasses import dataclass
from typing import Optional, List
 
@dataclass
class Candidate:
    platform_id: str; title: str; artist: str; duration_ms: Optional[int]
 
@dataclass
class MatchResult:
    candidate: Candidate; confidence: float; match_method: str
 
class SmartMatcher:
    EXACT=0.95; STRONG=0.80; PARTIAL=0.60
    _NOISE = re.compile(r'\(feat\..*?\)|\[.*?\]|\(.*?remix.*?\)|\(.*?version.*?\)', re.IGNORECASE)
 
    def _norm(self, t): return re.sub(r'\s+',' ', self._NOISE.sub('',t).lower().strip())
    def _sim(self, a, b): return SequenceMatcher(None, a, b).ratio()
    def _dur(self, d1, d2):
        if not d1 or not d2: return 0.5
        diff = abs(d1-d2)
        return 1.0 if diff<2000 else 0.8 if diff<5000 else 0.5 if diff<10000 else 0.0
 
    def score(self, src_title, src_artist, src_dur, cand: Candidate) -> MatchResult:
        t = self._sim(self._norm(src_title), self._norm(cand.title))
        a = self._sim(self._norm(src_artist), self._norm(cand.artist))
        d = self._dur(src_dur, cand.duration_ms)
        conf = t*0.45 + a*0.40 + d*0.15
        method = ('exact' if conf>=self.EXACT else 'strong' if conf>=self.STRONG
                  else 'partial' if conf>=self.PARTIAL else 'no_match')
        return MatchResult(candidate=cand, confidence=round(conf,4), match_method=method)
 
    def best_match(self, src_title, src_artist, src_dur, candidates: List[Candidate]):
        if not candidates: return None
        best = sorted([self.score(src_title,src_artist,src_dur,c) for c in candidates],
                       key=lambda r: r.confidence, reverse=True)[0]
        return best if best.confidence >= self.PARTIAL else None
 
matcher = SmartMatcher()