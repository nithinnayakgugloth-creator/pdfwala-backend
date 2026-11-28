
from datetime import datetime, timezone
from database import db


class UploadedFile(db.Model):
    __tablename__ = "uploaded_files"

    id = db.Column(db.Integer, primary_key=True)
    original_name = db.Column(db.String(255), nullable=False)
    stored_name = db.Column(db.String(255), unique=True, nullable=False)
    file_path = db.Column(db.String(1000), nullable=False)
    file_type = db.Column(db.String(20), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False)
    owner_id = db.Column(db.String(100), nullable=False, default="demo-user")
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "original_name": self.original_name,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "owner_id": self.owner_id,
            "created_at": self.created_at.isoformat(),
        }
