"""
Checkpoint management for fault-tolerant scraping
"""
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from config import CHECKPOINT_DIR
from utils.logger import logger


class CheckpointManager:
    """
    Manages checkpoints for resumable scraping
    Stores progress state to recover from interruptions
    """
    
    def __init__(self, project_key: str):
        """
        Initialize checkpoint manager for a project
        
        Args:
            project_key: Jira project key (e.g., 'KAFKA')
        """
        self.project_key = project_key
        self.checkpoint_file = os.path.join(
            CHECKPOINT_DIR, 
            f"{project_key}_checkpoint.json"
        )
        self.state = self._load_checkpoint()
    
    def _load_checkpoint(self) -> Dict[str, Any]:
        """
        Load checkpoint from file if it exists
        
        Returns:
            Checkpoint state dictionary
        """
        if os.path.exists(self.checkpoint_file):
            try:
                with open(self.checkpoint_file, 'r') as f:
                    state = json.load(f)
                    logger.info(
                        f"Loaded checkpoint for {self.project_key}: "
                        f"{state.get('issues_scraped', 0)} issues scraped"
                    )
                    return state
            except json.JSONDecodeError:
                logger.warning(
                    f"Corrupted checkpoint file for {self.project_key}, "
                    "starting fresh"
                )
        
        return {
            "project_key": self.project_key,
            "issues_scraped": 0,
            "last_issue_key": None,
            "start_at": 0,
            "completed": False,
            "last_updated": None
        }
    
    def save_checkpoint(self) -> None:
        """
        Save current state to checkpoint file
        """
        self.state["last_updated"] = datetime.now().isoformat()
        
        try:
            # Write to temporary file first, then rename (atomic operation)
            temp_file = f"{self.checkpoint_file}.tmp"
            with open(temp_file, 'w') as f:
                json.dump(self.state, f, indent=2)
            os.replace(temp_file, self.checkpoint_file)
            
            logger.debug(f"Checkpoint saved for {self.project_key}")
        except Exception as e:
            logger.error(f"Failed to save checkpoint: {e}")
    
    def update_progress(
        self, 
        issues_scraped: int, 
        last_issue_key: str, 
        start_at: int
    ) -> None:
        """
        Update scraping progress
        
        Args:
            issues_scraped: Total number of issues scraped
            last_issue_key: Key of the last scraped issue
            start_at: Current pagination offset
        """
        self.state["issues_scraped"] = issues_scraped
        self.state["last_issue_key"] = last_issue_key
        self.state["start_at"] = start_at
        self.save_checkpoint()
    
    def mark_completed(self) -> None:
        """
        Mark scraping as completed for this project
        """
        self.state["completed"] = True
        self.save_checkpoint()
        logger.info(f"Project {self.project_key} scraping completed")
    
    def is_completed(self) -> bool:
        """
        Check if scraping is completed
        
        Returns:
            True if completed, False otherwise
        """
        return self.state.get("completed", False)
    
    def get_start_at(self) -> int:
        """
        Get the pagination offset to resume from
        
        Returns:
            Starting offset for pagination
        """
        return self.state.get("start_at", 0)
    
    def reset(self) -> None:
        """
        Reset checkpoint (for fresh scraping)
        """
        self.state = {
            "project_key": self.project_key,
            "issues_scraped": 0,
            "last_issue_key": None,
            "start_at": 0,
            "completed": False,
            "last_updated": None
        }
        self.save_checkpoint()
        logger.info(f"Checkpoint reset for {self.project_key}")

