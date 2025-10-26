"""
Main scraping logic for Jira issues
"""
import asyncio
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from tqdm.asyncio import tqdm
from config import (
    PROJECTS,
    MAX_RESULTS_PER_PAGE,
    MAX_CONCURRENT_REQUESTS,
    RAW_DATA_DIR
)
from scraper.jira_client import JiraClient
from utils.checkpoint import CheckpointManager
from utils.logger import logger


class JiraScraper:
    """
    Scrapes issues from Apache Jira projects
    """
    
    def __init__(self, projects: List[str] = None):
        """
        Initialize scraper
        
        Args:
            projects: List of project keys to scrape
        """
        self.projects = projects or PROJECTS
        self.client: JiraClient = None
        self.stats = {
            "total_issues": 0,
            "total_comments": 0,
            "projects_completed": 0,
            "errors": 0
        }
    
    async def scrape_all_projects(self) -> Dict[str, Any]:
        """
        Scrape all configured projects
        
        Returns:
            Scraping statistics
        """
        logger.info(f"Starting to scrape {len(self.projects)} projects: {self.projects}")
        
        async with JiraClient() as client:
            self.client = client
            
            for project in self.projects:
                try:
                    await self.scrape_project(project)
                    self.stats["projects_completed"] += 1
                except Exception as e:
                    logger.error(f"Failed to scrape project {project}: {e}")
                    self.stats["errors"] += 1
        
        logger.info(f"Scraping completed. Stats: {self.stats}")
        return self.stats
    
    async def scrape_project(self, project_key: str) -> None:
        """
        Scrape all issues from a project
        
        Args:
            project_key: Jira project key (e.g., 'KAFKA')
        """
        logger.info(f"Starting to scrape project: {project_key}")
        
        checkpoint = CheckpointManager(project_key)
        
        if checkpoint.is_completed():
            logger.info(f"Project {project_key} already completed, skipping")
            return
        
        # Prepare output file
        output_file = os.path.join(RAW_DATA_DIR, f"{project_key}_raw.jsonl")
        mode = "a" if checkpoint.get_start_at() > 0 else "w"
        
        # JQL query to get all issues from project, ordered by created date
        jql = f"project = {project_key} ORDER BY created ASC"
        
        start_at = checkpoint.get_start_at()
        issues_scraped = checkpoint.state["issues_scraped"]
        
        # First, get total count
        initial_result = await self.client.search_issues(
            jql=jql,
            start_at=0,
            max_results=1
        )
        total_issues = initial_result.get("total", 0)
        
        if total_issues == 0:
            logger.warning(f"No issues found for project {project_key}")
            checkpoint.mark_completed()
            return
        
        logger.info(f"Project {project_key}: {total_issues} total issues")
        
        # Progress bar
        with tqdm(
            total=total_issues,
            initial=issues_scraped,
            desc=f"Scraping {project_key}",
            unit="issue"
        ) as pbar:
            
            with open(output_file, mode, encoding="utf-8") as f:
                
                while start_at < total_issues:
                    # Fetch batch of issues
                    result = await self.client.search_issues(
                        jql=jql,
                        start_at=start_at,
                        max_results=MAX_RESULTS_PER_PAGE
                    )
                    
                    issues = result.get("issues", [])
                    
                    if not issues:
                        logger.warning(
                            f"No issues returned at offset {start_at}, "
                            "assuming end of results"
                        )
                        break
                    
                    # Process issues
                    for issue in issues:
                        try:
                            # Extract and save issue data
                            issue_data = self._extract_issue_data(issue)
                            
                            # Write to file
                            f.write(json.dumps(issue_data, ensure_ascii=False) + "\n")
                            f.flush()  # Ensure data is written
                            
                            issues_scraped += 1
                            self.stats["total_issues"] += 1
                            self.stats["total_comments"] += len(
                                issue_data.get("comments", [])
                            )
                            
                            pbar.update(1)
                            
                        except Exception as e:
                            logger.error(
                                f"Error processing issue "
                                f"{issue.get('key', 'unknown')}: {e}"
                            )
                            self.stats["errors"] += 1
                    
                    # Update checkpoint
                    start_at += len(issues)
                    last_issue_key = issues[-1].get("key") if issues else None
                    checkpoint.update_progress(
                        issues_scraped=issues_scraped,
                        last_issue_key=last_issue_key,
                        start_at=start_at
                    )
                    
                    # Rate limiting between batches
                    await asyncio.sleep(0.5)
        
        # Mark as completed
        checkpoint.mark_completed()
        logger.info(
            f"Completed scraping {project_key}: "
            f"{issues_scraped} issues, "
            f"{self.stats['total_comments']} comments"
        )
    
    def _extract_issue_data(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and structure issue data
        
        Args:
            issue: Raw issue data from API
            
        Returns:
            Structured issue data
        """
        fields = issue.get("fields", {})
        
        # Extract comments
        comments = []
        comment_data = fields.get("comment", {})
        if isinstance(comment_data, dict):
            for comment in comment_data.get("comments", []):
                comments.append({
                    "id": comment.get("id"),
                    "author": self._extract_user(comment.get("author")),
                    "body": comment.get("body", ""),
                    "created": comment.get("created"),
                    "updated": comment.get("updated")
                })
        
        # Structure the data
        issue_data = {
            "key": issue.get("key"),
            "id": issue.get("id"),
            "self": issue.get("self"),
            "summary": fields.get("summary", ""),
            "description": fields.get("description", ""),
            "status": self._extract_status(fields.get("status")),
            "priority": self._extract_priority(fields.get("priority")),
            "issuetype": self._extract_issuetype(fields.get("issuetype")),
            "resolution": self._extract_resolution(fields.get("resolution")),
            "assignee": self._extract_user(fields.get("assignee")),
            "reporter": self._extract_user(fields.get("reporter")),
            "created": fields.get("created"),
            "updated": fields.get("updated"),
            "resolutiondate": fields.get("resolutiondate"),
            "labels": fields.get("labels", []),
            "components": [
                comp.get("name") for comp in fields.get("components", [])
            ],
            "versions": [
                ver.get("name") for ver in fields.get("versions", [])
            ],
            "fixVersions": [
                ver.get("name") for ver in fields.get("fixVersions", [])
            ],
            "comments": comments,
            "comment_count": len(comments),
            "scraped_at": datetime.now().isoformat()
        }
        
        return issue_data
    
    @staticmethod
    def _extract_user(user_data: Dict[str, Any]) -> Optional[str]:
        """Extract username from user object"""
        if not user_data:
            return None
        return user_data.get("displayName") or user_data.get("name")
    
    @staticmethod
    def _extract_status(status_data: Dict[str, Any]) -> Optional[str]:
        """Extract status name"""
        if not status_data:
            return None
        return status_data.get("name")
    
    @staticmethod
    def _extract_priority(priority_data: Dict[str, Any]) -> Optional[str]:
        """Extract priority name"""
        if not priority_data:
            return None
        return priority_data.get("name")
    
    @staticmethod
    def _extract_issuetype(issuetype_data: Dict[str, Any]) -> Optional[str]:
        """Extract issue type name"""
        if not issuetype_data:
            return None
        return issuetype_data.get("name")
    
    @staticmethod
    def _extract_resolution(resolution_data: Dict[str, Any]) -> Optional[str]:
        """Extract resolution name"""
        if not resolution_data:
            return None
        return resolution_data.get("name")

