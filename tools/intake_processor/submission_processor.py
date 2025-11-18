"""Submission processing and storage."""
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime
import hashlib
from shared.config import Config
from loguru import logger


class SubmissionProcessor:
    """Process and manage form submissions."""

    def __init__(self):
        self.storage_dir = Config.INTAKE_STORAGE_PATH
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.submissions_file = self.storage_dir / 'submissions.json'
        self.attachments_dir = self.storage_dir / 'attachments'
        self.attachments_dir.mkdir(parents=True, exist_ok=True)

        # Load existing submissions
        self.submissions = self._load_submissions()

    def _load_submissions(self) -> List[Dict]:
        """Load submissions from storage."""
        if self.submissions_file.exists():
            with open(self.submissions_file, 'r') as f:
                return json.load(f)
        return []

    def _save_submissions(self):
        """Save submissions to storage."""
        with open(self.submissions_file, 'w') as f:
            json.dump(self.submissions, f, indent=2)

    def save_submission(self, data: Dict[str, Any], attachments: List = None) -> str:
        """
        Save a new submission.

        Args:
            data: Submission data
            attachments: List of uploaded files

        Returns:
            Submission ID
        """
        # Generate submission ID
        submission_id = f"SUB-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Save attachments
        attachment_paths = []
        if attachments:
            for idx, file in enumerate(attachments):
                file_path = self.attachments_dir / f"{submission_id}_{idx}_{file.name}"
                with open(file_path, 'wb') as f:
                    f.write(file.getbuffer())
                attachment_paths.append(str(file_path))

        # Create submission record
        submission = {
            'id': submission_id,
            'status': 'Pending',
            'routed_to': None,
            'attachment_paths': attachment_paths,
            **data
        }

        self.submissions.append(submission)
        self._save_submissions()

        logger.info(f"Saved submission: {submission_id}")

        # TODO: Send confirmation email
        # TODO: Route based on rules

        return submission_id

    def check_duplicate(self, data: Dict[str, Any], threshold: float = 0.8) -> Tuple[bool, Optional[str]]:
        """
        Check if submission is a potential duplicate.

        Args:
            data: Submission data
            threshold: Similarity threshold (0-1)

        Returns:
            Tuple of (is_duplicate, duplicate_id)
        """
        # Simple duplicate detection based on email and subject similarity
        for submission in self.submissions:
            if submission['email'] == data['email']:
                # Check subject similarity
                if self._text_similarity(submission['subject'], data['subject']) > threshold:
                    return True, submission['id']

        return False, None

    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate simple text similarity."""
        # Very simple similarity: common words / total words
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        common = words1.intersection(words2)
        total = words1.union(words2)

        return len(common) / len(total)

    def get_all_submissions(self) -> List[Dict]:
        """Get all submissions."""
        return self.submissions

    def get_submission(self, submission_id: str) -> Optional[Dict]:
        """Get a specific submission."""
        for submission in self.submissions:
            if submission['id'] == submission_id:
                return submission
        return None

    def update_status(self, submission_id: str, status: str) -> bool:
        """Update submission status."""
        for submission in self.submissions:
            if submission['id'] == submission_id:
                submission['status'] = status
                submission['updated_at'] = datetime.now().isoformat()
                self._save_submissions()
                logger.info(f"Updated submission {submission_id} status to {status}")
                return True
        return False

    def get_stats(self) -> Dict[str, int]:
        """Get submission statistics."""
        today = datetime.now().date()

        stats = {
            'total': len(self.submissions),
            'today': 0,
            'pending': 0,
            'processed': 0,
        }

        for submission in self.submissions:
            # Count today's submissions
            submitted_date = datetime.fromisoformat(submission['submitted_at']).date()
            if submitted_date == today:
                stats['today'] += 1

            # Count by status
            if submission['status'] == 'Pending':
                stats['pending'] += 1
            elif submission['status'] in ['Processing', 'Completed']:
                stats['processed'] += 1

        return stats
