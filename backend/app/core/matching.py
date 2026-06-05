import re
from difflib import SequenceMatcher
from dataclasses import dataclass
from typing import Optional

@dataclass
class TrackCandidate:
    platform_id: str
    title: str
    artist: str
    album: Optional[str]
    duration_ms: Optional[int]
    popularity: Optional[int]

@dataclass
class MatchResult:
    candidate: TrackCandidate
    confidence: float
    match_method: str

class SmartMatchingEngine:
    """Multi-signal track matching with confidence scoring."""

    EXACT_THRESHOLD   = 0.95
    STRONG_THRESHOLD  = 0.80
    PARTIAL_THRESHOLD = 0.60

    def _normalize(self, text: str) -> str:
        text = text.lower().strip()
        text = re.sub(r'\(feat\..*?\)', '', text)
        text = re.sub(r'\[.*?\]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _similarity(self, a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio()

    def _duration_score(self, d1: Optional[int], d2: Optional[int]) -> float:
        if not d1 or not d2:
            return 0.5  # neutral
        diff = abs(d1 - d2)
        if diff < 2000:    return 1.0
        if diff < 5000:    return 0.8
        if diff < 10000:   return 0.5
        return 0.0

    def score(self, source_title: str, source_artist: str,
              source_duration_ms: Optional[int],
              candidate: TrackCandidate) -> MatchResult:

        t1  = self._normalize(source_title)
        t2  = self._normalize(candidate.title)
        a1  = self._normalize(source_artist)
        a2  = self._normalize(candidate.artist)

        title_score    = self._similarity(t1, t2)
        artist_score   = self._similarity(a1, a2)
        duration_score = self._duration_score(source_duration_ms,
                             candidate.duration_ms)

        # Weighted composite
        confidence = (title_score * 0.45 +
                      artist_score * 0.40 +
                      duration_score * 0.15)

        method = ('exact' if confidence >= self.EXACT_THRESHOLD else
                  'strong' if confidence >= self.STRONG_THRESHOLD else
                  'partial' if confidence >= self.PARTIAL_THRESHOLD else 'no_match')

        return MatchResult(candidate=candidate,
                           confidence=round(confidence, 4),
                           match_method=method)

    def best_match(self, source_title: str, source_artist: str,
                   source_duration_ms: Optional[int],
                   candidates: list[TrackCandidate]) -> Optional[MatchResult]:

        results = [self.score(source_title, source_artist,
                              source_duration_ms, c)
                   for c in candidates]

        results.sort(key=lambda r: r.confidence, reverse=True)
        best = results[0] if results else None

        if best and best.confidence >= self.PARTIAL_THRESHOLD:
            return best
        return None

matcher = SmartMatchingEngine()