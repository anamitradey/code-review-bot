from app.services.db_service import SessionLocal


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except:  # pragma: no cover - re-raise unexpected DB errors
        db.rollback()
        raise
    finally:
        db.close()
