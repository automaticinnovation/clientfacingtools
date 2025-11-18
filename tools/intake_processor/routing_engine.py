"""Routing engine for directing submissions to appropriate destinations."""
import json
from pathlib import Path
from typing import List, Dict, Any
from shared.config import Config
from loguru import logger


class RoutingEngine:
    """Engine for routing submissions based on rules."""

    def __init__(self):
        self.storage_dir = Config.INTAKE_STORAGE_PATH
        self.rules_file = self.storage_dir / 'routing_rules.json'
        self.rules = self._load_rules()

    def _load_rules(self) -> List[Dict]:
        """Load routing rules from storage."""
        if self.rules_file.exists():
            with open(self.rules_file, 'r') as f:
                return json.load(f)
        return []

    def _save_rules(self):
        """Save routing rules to storage."""
        with open(self.rules_file, 'w') as f:
            json.dump(self.rules, f, indent=2)

    def get_rules(self) -> List[Dict]:
        """Get all routing rules."""
        return self.rules

    def add_rule(self, rule: Dict[str, Any]) -> bool:
        """Add a new routing rule."""
        try:
            self.rules.append(rule)
            self._save_rules()
            logger.info(f"Added routing rule: {rule['name']}")
            return True
        except Exception as e:
            logger.error(f"Error adding routing rule: {str(e)}")
            return False

    def delete_rule(self, index: int) -> bool:
        """Delete a routing rule."""
        try:
            if 0 <= index < len(self.rules):
                deleted_rule = self.rules.pop(index)
                self._save_rules()
                logger.info(f"Deleted routing rule: {deleted_rule['name']}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting routing rule: {str(e)}")
            return False

    def route_submission(self, submission: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route a submission based on configured rules.

        Args:
            submission: Submission data

        Returns:
            Routing result with destination information
        """
        for rule in self.rules:
            if self._evaluate_condition(rule['condition'], submission):
                logger.info(f"Matched routing rule: {rule['name']}")
                return {
                    'matched_rule': rule['name'],
                    'destination': rule['destination'],
                    'config': rule.get('config', {})
                }

        # Default routing if no rules match
        return {
            'matched_rule': 'default',
            'destination': 'manual_review',
            'config': {}
        }

    def _evaluate_condition(self, condition: str, submission: Dict[str, Any]) -> bool:
        """
        Evaluate a routing condition.

        Args:
            condition: Condition string (e.g., "priority equals Urgent")
            submission: Submission data

        Returns:
            True if condition is met, False otherwise
        """
        try:
            parts = condition.split()
            if len(parts) < 3:
                return False

            field = parts[0]
            operator = parts[1]
            value = ' '.join(parts[2:])

            submission_value = submission.get(field, '')

            if operator == 'equals':
                return str(submission_value).lower() == value.lower()
            elif operator == 'contains':
                return value.lower() in str(submission_value).lower()
            elif operator == 'starts_with':
                return str(submission_value).lower().startswith(value.lower())
            elif operator == 'ends_with':
                return str(submission_value).lower().endswith(value.lower())

            return False
        except Exception as e:
            logger.error(f"Error evaluating condition: {str(e)}")
            return False
