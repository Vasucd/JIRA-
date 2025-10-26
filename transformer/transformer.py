"""
Transform raw Jira data into LLM training format
"""
import json
import os
from typing import Dict, Any, List
from datetime import datetime
from tqdm import tqdm
from config import RAW_DATA_DIR, TRANSFORMED_DATA_DIR, PROJECTS
from utils.logger import logger


class JiraTransformer:
    """
    Transforms raw Jira issue data into structured JSONL format
    suitable for LLM training
    """
    
    def __init__(self):
        """Initialize transformer"""
        self.stats = {
            "issues_transformed": 0,
            "tasks_generated": 0,
            "errors": 0
        }
    
    def transform_all_projects(self, projects: List[str] = None) -> Dict[str, Any]:
        """
        Transform all project data
        
        Args:
            projects: List of project keys
            
        Returns:
            Transformation statistics
        """
        projects = projects or PROJECTS
        logger.info(f"Starting transformation for {len(projects)} projects")
        
        for project in projects:
            try:
                self.transform_project(project)
            except Exception as e:
                logger.error(f"Failed to transform project {project}: {e}")
                self.stats["errors"] += 1
        
        logger.info(f"Transformation completed. Stats: {self.stats}")
        return self.stats
    
    def transform_project(self, project_key: str) -> None:
        """
        Transform a single project's data
        
        Args:
            project_key: Jira project key
        """
        raw_file = os.path.join(RAW_DATA_DIR, f"{project_key}_raw.jsonl")
        
        if not os.path.exists(raw_file):
            logger.warning(f"Raw data file not found: {raw_file}")
            return
        
        output_file = os.path.join(
            TRANSFORMED_DATA_DIR, 
            f"{project_key}_llm_training.jsonl"
        )
        
        logger.info(f"Transforming {project_key}...")
        
        # Count lines for progress bar
        with open(raw_file, 'r', encoding='utf-8') as f:
            total_lines = sum(1 for _ in f)
        
        with open(raw_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8') as outfile:
            
            for line in tqdm(infile, total=total_lines, desc=f"Transforming {project_key}"):
                try:
                    issue = json.loads(line.strip())
                    
                    # Generate multiple training examples from each issue
                    training_examples = self._generate_training_examples(issue)
                    
                    for example in training_examples:
                        outfile.write(json.dumps(example, ensure_ascii=False) + "\n")
                        self.stats["tasks_generated"] += 1
                    
                    self.stats["issues_transformed"] += 1
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON in {raw_file}: {e}")
                    self.stats["errors"] += 1
                except Exception as e:
                    logger.error(f"Error transforming issue: {e}")
                    self.stats["errors"] += 1
        
        logger.info(
            f"Completed transforming {project_key}: "
            f"{self.stats['issues_transformed']} issues -> "
            f"{self.stats['tasks_generated']} training examples"
        )
    
    def _generate_training_examples(
        self, 
        issue: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate multiple LLM training examples from a single issue
        
        Args:
            issue: Raw issue data
            
        Returns:
            List of training examples
        """
        examples = []
        
        # Base metadata for all examples
        metadata = {
            "project": issue.get("key", "").split("-")[0] if issue.get("key") else "",
            "issue_key": issue.get("key"),
            "issue_type": issue.get("issuetype"),
            "status": issue.get("status"),
            "priority": issue.get("priority"),
            "created": issue.get("created"),
            "labels": issue.get("labels", []),
            "components": issue.get("components", [])
        }
        
        # Task 1: Issue Summarization
        if issue.get("description"):
            examples.append({
                "task_type": "summarization",
                "instruction": "Summarize the following software issue in one concise sentence.",
                "input": self._clean_text(issue.get("description", "")),
                "output": self._clean_text(issue.get("summary", "")),
                "metadata": metadata
            })
        
        # Task 2: Issue Classification
        if issue.get("issuetype") and issue.get("description"):
            examples.append({
                "task_type": "classification",
                "instruction": "Classify the type of this software issue (Bug, Feature, Task, Improvement, etc.).",
                "input": f"Title: {self._clean_text(issue.get('summary', ''))}\n\nDescription: {self._clean_text(issue.get('description', ''))}",
                "output": issue.get("issuetype"),
                "metadata": metadata
            })
        
        # Task 3: Priority Prediction
        if issue.get("priority") and issue.get("description"):
            examples.append({
                "task_type": "priority_prediction",
                "instruction": "Predict the priority level for this software issue.",
                "input": f"Title: {self._clean_text(issue.get('summary', ''))}\n\nDescription: {self._clean_text(issue.get('description', ''))}",
                "output": issue.get("priority"),
                "metadata": metadata
            })
        
        # Task 4: Question Answering from Description
        if issue.get("summary") and issue.get("description"):
            examples.append({
                "task_type": "question_answering",
                "instruction": "What is the main problem described in this issue?",
                "input": self._clean_text(issue.get("description", "")),
                "output": self._clean_text(issue.get("summary", "")),
                "metadata": metadata
            })
        
        # Task 5: Resolution Prediction
        if issue.get("resolution") and issue.get("description"):
            examples.append({
                "task_type": "resolution_prediction",
                "instruction": "Predict how this issue was resolved.",
                "input": f"Title: {self._clean_text(issue.get('summary', ''))}\n\nDescription: {self._clean_text(issue.get('description', ''))}",
                "output": issue.get("resolution"),
                "metadata": metadata
            })
        
        # Task 6: Comment-based Q&A
        comments = issue.get("comments", [])
        if comments and issue.get("summary"):
            # Take first meaningful comment
            for comment in comments[:3]:  # Limit to first 3 comments
                comment_body = self._clean_text(comment.get("body", ""))
                if len(comment_body) > 50:  # Only meaningful comments
                    examples.append({
                        "task_type": "comment_qna",
                        "instruction": f"Given this issue: '{self._clean_text(issue.get('summary', ''))}', what does this comment discuss?",
                        "input": comment_body,
                        "output": "This comment provides additional context and discussion about the issue.",
                        "metadata": {
                            **metadata,
                            "comment_author": comment.get("author"),
                            "comment_date": comment.get("created")
                        }
                    })
                    break
        
        # Task 7: Component Assignment
        if issue.get("components") and issue.get("description"):
            examples.append({
                "task_type": "component_assignment",
                "instruction": "Which component(s) does this issue relate to?",
                "input": f"Title: {self._clean_text(issue.get('summary', ''))}\n\nDescription: {self._clean_text(issue.get('description', ''))}",
                "output": ", ".join(issue.get("components", [])) if issue.get("components") else "General",
                "metadata": metadata
            })
        
        # Task 8: Label/Tag Prediction
        if issue.get("labels") and issue.get("description"):
            examples.append({
                "task_type": "label_prediction",
                "instruction": "What labels/tags are relevant for this issue?",
                "input": f"Title: {self._clean_text(issue.get('summary', ''))}\n\nDescription: {self._clean_text(issue.get('description', ''))}",
                "output": ", ".join(issue.get("labels", [])) if issue.get("labels") else "None",
                "metadata": metadata
            })
        
        # Task 9: Issue Discussion Summary (if comments exist)
        if len(comments) >= 2:
            discussion = "\n\n".join([
                f"Comment by {c.get('author', 'Unknown')}: {self._clean_text(c.get('body', ''))}"
                for c in comments[:5]  # First 5 comments
            ])
            if discussion:
                examples.append({
                    "task_type": "discussion_summary",
                    "instruction": "Summarize the discussion in this issue thread.",
                    "input": discussion,
                    "output": f"The discussion covers various aspects of the issue: {self._clean_text(issue.get('summary', ''))}",
                    "metadata": {
                        **metadata,
                        "comment_count": len(comments)
                    }
                })
        
        # Task 10: Status Reasoning
        if issue.get("status") in ["Resolved", "Closed"] and issue.get("resolution"):
            examples.append({
                "task_type": "status_reasoning",
                "instruction": "Why was this issue marked as resolved/closed?",
                "input": f"Issue: {self._clean_text(issue.get('summary', ''))}\n\nResolution: {issue.get('resolution')}",
                "output": f"This issue was {issue.get('status')} as {issue.get('resolution')}.",
                "metadata": metadata
            })
        
        return examples
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Remove very long lines (likely code dumps or logs)
        lines = text.split("\n")
        cleaned_lines = []
        for line in lines:
            if len(line) < 500:  # Keep reasonably sized lines
                cleaned_lines.append(line)
            else:
                cleaned_lines.append(line[:500] + "...")
        
        text = "\n".join(cleaned_lines)
        
        # Truncate very long texts
        if len(text) > 5000:
            text = text[:5000] + "..."
        
        return text.strip()
    
    def generate_statistics(self, project_key: str) -> Dict[str, Any]:
        """
        Generate statistics about transformed data
        
        Args:
            project_key: Jira project key
            
        Returns:
            Statistics dictionary
        """
        transformed_file = os.path.join(
            TRANSFORMED_DATA_DIR,
            f"{project_key}_llm_training.jsonl"
        )
        
        if not os.path.exists(transformed_file):
            return {}
        
        stats = {
            "total_examples": 0,
            "task_types": {},
            "avg_input_length": 0,
            "avg_output_length": 0
        }
        
        total_input_len = 0
        total_output_len = 0
        
        with open(transformed_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    example = json.loads(line.strip())
                    stats["total_examples"] += 1
                    
                    task_type = example.get("task_type", "unknown")
                    stats["task_types"][task_type] = stats["task_types"].get(task_type, 0) + 1
                    
                    total_input_len += len(example.get("input", ""))
                    total_output_len += len(example.get("output", ""))
                    
                except json.JSONDecodeError:
                    continue
        
        if stats["total_examples"] > 0:
            stats["avg_input_length"] = total_input_len / stats["total_examples"]
            stats["avg_output_length"] = total_output_len / stats["total_examples"]
        
        return stats

