import pytest
from app.core.matching import SmartMatchingEngine, TrackCandidate

engine = SmartMatchingEngine()

def make_candidate(title, artist, duration=None):
    return TrackCandidate(platform_id='id1', title=title,
                          artist=artist, album=None,
                          duration_ms=duration, popularity=0)

def test_exact_match():
    c = make_candidate('Bohemian Rhapsody', 'Queen', 354000)
    result = engine.score('Bohemian Rhapsody', 'Queen', 354000, c)
    assert result.confidence >= 0.95
    assert result.match_method == 'exact'

def test_feat_normalization():
    c = make_candidate('Blinding Lights', 'The Weeknd', 201000)
    result = engine.score(
        'Blinding Lights (feat. Travis Scott)', 'The Weeknd', 201000, c
    )
    assert result.confidence >= 0.80

def test_no_match():
    c = make_candidate('Totally Different Song', 'Unknown Artist', 180000)
    result = engine.score('Bohemian Rhapsody', 'Queen', 354000, c)
    assert result.match_method == 'no_match'

def test_best_match_picks_highest():
    candidates = [
        make_candidate('Bohemian Rhapsody', 'Queer', 354000),
        make_candidate('Bohemian Rhapsody', 'Queen', 354000),
        make_candidate('Bohemian', 'Queen', 250000),
    ]
    best = engine.best_match('Bohemian Rhapsody', 'Queen', 354000, candidates)
    assert best.candidate.artist == 'Queen'
    assert best.confidence >= 0.95