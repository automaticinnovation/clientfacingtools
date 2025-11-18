"""Approval processing engine."""
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from shared.config import Config
from loguru import logger


class ApprovalEngine:
    """Engine for managing approval workflows."""

    def __init__(self):
        self.storage_dir = Config.INTAKE_STORAGE_PATH / 'approvals'
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.requests_file = self.storage_dir / 'requests.json'
        self.requests = self._load_requests()

    def _load_requests(self) -> List[Dict]:
        """Load approval requests from storage."""
        if self.requests_file.exists():
            with open(self.requests_file, 'r') as f:
                return json.load(f)
        return []

    def _save_requests(self):
        """Save approval requests to storage."""
        with open(self.requests_file, 'w') as f:
            json.dump(self.requests, f, indent=2)

    def create_request(self, data: Dict[str, Any], attachments: List = None) -> str:
        """Create a new approval request."""
        request_id = f"APR-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        request = {
            'id': request_id,
            'status': 'Pending',
            'current_stage': 1,
            'submitted_at': datetime.now().isoformat(),
            'history': [],
            **data
        }

        self.requests.append(request)
        self._save_requests()

        logger.info(f"Created approval request: {request_id}")
        return request_id

    def process_approval(self, request_id: str, decision: str, comments: str = "") -> bool:
        """Process an approval decision."""
        for request in self.requests:
            if request['id'] == request_id:
                request['history'].append({
                    'stage': request['current_stage'],
                    'decision': decision,
                    'comments': comments,
                    'timestamp': datetime.now().isoformat()
                })

                if decision == 'approved':
                    if request['current_stage'] < len(request['approvers']):
                        request['current_stage'] += 1
                    else:
                        request['status'] = 'Approved'
                else:
                    request['status'] = 'Rejected'

                self._save_requests()
                return True
        return False

    def get_pending_approvals(self, user_email: str) -> List[Dict]:
        """Get pending approvals for a user."""
        pending = []
        for request in self.requests:
            if request['status'] == 'Pending':
                stage = request['current_stage'] - 1
                if stage < len(request['approvers']) and request['approvers'][stage]['email'] == user_email:
                    pending.append(request)
        return pending

    def get_all_requests(self) -> List[Dict]:
        """Get all approval requests."""
        return self.requests

    def get_stats(self) -> Dict[str, int]:
        """Get approval statistics."""
        today = datetime.now().date()
        return {
            'pending': sum(1 for r in self.requests if r['status'] == 'Pending'),
            'approved_today': sum(1 for r in self.requests
                                 if r['status'] == 'Approved' and
                                 datetime.fromisoformat(r['submitted_at']).date() == today),
        }
