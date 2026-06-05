from celery import Celery
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.conversion import Conversion
from app.core.matching import matcher
import logging

celery_app = Celery('uph', broker=settings.REDIS_URL, backend=settings.REDIS_URL)

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def run_conversion(self, conversion_id: str):
    db = SessionLocal()
    try:
        conversion = db.query(Conversion).get(conversion_id)
        conversion.status = 'processing'
        db.commit()

        source_svc = get_service(conversion.source_platform)
        target_svc = get_service(conversion.target_platform)

        tracks = source_svc.get_tracks(conversion.source_playlist_id)
        conversion.total_tracks = len(tracks)
        db.commit()

        matched, failed = [], []
        for track in tracks:
            candidates = target_svc.search(track.title, track.artist)
            result = matcher.best_match(
                track.title, track.artist, track.duration_ms, candidates
            )
            if result:
                matched.append(result.candidate.platform_id)
            else:
                failed.append({'title': track.title, 'artist': track.artist})

        target_playlist_id = target_svc.create_playlist(
            name=conversion.source_playlist.name,
            track_ids=matched
        )

        conversion.status = 'completed'
        conversion.matched_tracks = len(matched)
        conversion.failed_tracks = len(failed)
        conversion.match_rate = len(matched) / len(tracks) * 100
        conversion.error_log = {'failed': failed}
        db.commit()

    except Exception as exc:
        db.rollback()
        conversion.status = 'failed'
        db.commit()
        raise self.retry(exc=exc)
    finally:
        db.close()