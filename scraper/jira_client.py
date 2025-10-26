"""
Jira API client with fault tolerance and retry logic
"""
import asyncio
import aiohttp
from typing import Dict, Any, Optional, List
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)
from config import (
    JIRA_API_BASE,
    REQUEST_TIMEOUT,
    MAX_RETRIES,
    INITIAL_RETRY_DELAY,
    RATE_LIMIT_DELAY,
    RATE_LIMIT_429_DELAY,
    MAX_RESULTS_PER_PAGE,
    ISSUE_FIELDS
)
from utils.logger import logger


class JiraAPIError(Exception):
    """Custom exception for Jira API errors"""
    pass


class JiraClient:
    """
    Async Jira API client with built-in retry logic and rate limiting
    """
    
    def __init__(self):
        """Initialize Jira client"""
        self.base_url = JIRA_API_BASE
        self.session: Optional[aiohttp.ClientSession] = None
        self.request_count = 0
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.create_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_session()
    
    async def create_session(self):
        """Create aiohttp session with timeout"""
        timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            headers={
                "Accept": "application/json",
                "User-Agent": "Apache-Jira-Scraper/1.0"
            }
        )
        logger.info("Jira API session created")
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            logger.info(f"Jira API session closed. Total requests: {self.request_count}")
    
    @retry(
        stop=stop_after_attempt(MAX_RETRIES),
        wait=wait_exponential(multiplier=INITIAL_RETRY_DELAY, min=1, max=60),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
        before_sleep=before_sleep_log(logger, 'WARNING')
    )
    async def _make_request(
        self, 
        endpoint: str, 
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make HTTP request with retry logic
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            JSON response data
            
        Raises:
            JiraAPIError: On non-recoverable errors
        """
        if not self.session:
            await self.create_session()
        
        url = f"{self.base_url}{endpoint}"
        
        # Rate limiting - be respectful
        await asyncio.sleep(RATE_LIMIT_DELAY)
        
        try:
            async with self.session.get(url, params=params) as response:
                self.request_count += 1
                
                # Handle rate limiting
                if response.status == 429:
                    logger.warning(
                        f"Rate limit hit (429). Waiting {RATE_LIMIT_429_DELAY}s..."
                    )
                    await asyncio.sleep(RATE_LIMIT_429_DELAY)
                    raise aiohttp.ClientError("Rate limit exceeded")
                
                # Handle server errors (5xx)
                if 500 <= response.status < 600:
                    error_text = await response.text()
                    logger.error(
                        f"Server error {response.status}: {error_text[:200]}"
                    )
                    raise aiohttp.ClientError(f"Server error: {response.status}")
                
                # Handle client errors (4xx, except 429 handled above)
                if 400 <= response.status < 500:
                    error_text = await response.text()
                    logger.error(
                        f"Client error {response.status}: {error_text[:200]}"
                    )
                    # Don't retry client errors (except 429)
                    raise JiraAPIError(
                        f"Client error {response.status}: {error_text[:200]}"
                    )
                
                # Success
                if response.status == 200:
                    data = await response.json()
                    return data
                
                # Unexpected status
                raise JiraAPIError(f"Unexpected status code: {response.status}")
                
        except asyncio.TimeoutError:
            logger.warning(f"Request timeout for {url}")
            raise
        except aiohttp.ClientError as e:
            logger.warning(f"Request failed for {url}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error for {url}: {e}")
            raise JiraAPIError(f"Unexpected error: {e}")
    
    async def search_issues(
        self,
        jql: str,
        start_at: int = 0,
        max_results: int = MAX_RESULTS_PER_PAGE,
        fields: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Search issues using JQL
        
        Args:
            jql: JQL query string
            start_at: Pagination offset
            max_results: Number of results per page
            fields: List of fields to retrieve
            
        Returns:
            Search results with issues and metadata
        """
        if fields is None:
            fields = ISSUE_FIELDS
        
        params = {
            "jql": jql,
            "startAt": start_at,
            "maxResults": max_results,
            "fields": ",".join(fields),
            "expand": "changelog"  # Get issue history
        }
        
        logger.debug(f"Searching issues: JQL='{jql}', startAt={start_at}")
        
        try:
            result = await self._make_request("/search", params)
            
            # Validate response structure
            if not isinstance(result, dict):
                raise JiraAPIError("Invalid response format")
            
            if "issues" not in result:
                logger.warning("Response missing 'issues' field")
                result["issues"] = []
            
            return result
            
        except JiraAPIError as e:
            logger.error(f"Failed to search issues: {e}")
            # Return empty result on non-recoverable errors
            return {
                "startAt": start_at,
                "maxResults": max_results,
                "total": 0,
                "issues": []
            }
    
    async def get_issue(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific issue
        
        Args:
            issue_key: Issue key (e.g., 'KAFKA-1234')
            
        Returns:
            Issue data or None if not found
        """
        try:
            result = await self._make_request(
                f"/issue/{issue_key}",
                params={"fields": ",".join(ISSUE_FIELDS), "expand": "changelog"}
            )
            return result
        except JiraAPIError as e:
            logger.error(f"Failed to get issue {issue_key}: {e}")
            return None
    
    async def get_issue_comments(self, issue_key: str) -> List[Dict[str, Any]]:
        """
        Get all comments for an issue
        
        Args:
            issue_key: Issue key
            
        Returns:
            List of comments
        """
        try:
            result = await self._make_request(f"/issue/{issue_key}/comment")
            return result.get("comments", [])
        except JiraAPIError as e:
            logger.error(f"Failed to get comments for {issue_key}: {e}")
            return []

