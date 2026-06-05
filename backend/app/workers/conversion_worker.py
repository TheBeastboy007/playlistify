import logging, asyncio
from datetime import datetime
from app.workers.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.conversion import Conversion
from app.models.playlist import Playlist, PlaylistTrack
from app.models.user import User
from app.core.matching import matcher, Candidate
from app.services import get_service
 
logger = logging.getLogger(__name__)
 
def await_sync(coro):
    loop = asyncio.new_event_loop()
    try: return loop.run_until_complete(coro)
    finally: loop.close()
 
@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def run_conversion(self, conversion_id: str):
    db = SessionLocal(); conv = None
    try:
        conv = db.query(Conversion).get(conversion_id)
        if not conv: return
        user = db.query(User).get(conv.user_id)
        conv.status = 'processing'; db.commit()
        src_pl = db.query(Playlist).get(conv.source_playlist_id)
        tracks = src_pl.tracks
        conv.total_tracks = len(tracks); db.commit()
        target_svc = get_service(conv.target_platform, user, db)
        matched_ids, failed = [], []
        for track in tracks:
            try:
                raw = await_sync(target_svc.search(track.title, track.artist))
                candidates = [Candidate(platform_id=c['platform_id'], title=c['title'],
                    artist=c['artist'], duration_ms=c.get('duration_ms')) for c in raw]
                result = matcher.best_match(track.title, track.artist, track.duration_ms, candidates)
                if result: matched_ids.append(result.candidate.platform_id)
                else: failed.append({'title':track.title,'artist':track.artist})
            except Exception as e:
                logger.warning(f'Match failed: {track.title} - {e}')
                failed.append({'title':track.title,'artist':track.artist})
        target_pid = await_sync(target_svc.create_playlist(
            name=src_pl.name+' (converted)', track_ids=matched_ids))
        tgt_pl = Playlist(user_id=conv.user_id, platform=conv.target_platform,
            platform_id=target_pid, name=src_pl.name+' (converted)', track_count=len(matched_ids))
        db.add(tgt_pl); db.flush()
        conv.target_playlist_id=tgt_pl.id; conv.status='completed'
        conv.matched_tracks=len(matched_ids); conv.failed_tracks=len(failed)
        conv.match_rate=round(len(matched_ids)/max(len(tracks),1)*100,2)
        conv.error_log={'failed':failed}; conv.completed_at=datetime.utcnow()
        db.commit()
    except Exception as exc:
        db.rollback()
        if conv: conv.status='failed'; db.commit()
        raise self.retry(exc=exc)
    finally: db.close()
