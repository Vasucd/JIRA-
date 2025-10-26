"""
Main entry point for Jira scraper and transformer
"""
import asyncio
import argparse
import sys
from typing import List
from config import PROJECTS
from scraper.scraper import JiraScraper
from transformer.transformer import JiraTransformer
from utils.logger import logger


async def run_scraper(projects: List[str], reset: bool = False) -> None:
    """
    Run the scraper
    
    Args:
        projects: List of project keys to scrape
        reset: Whether to reset checkpoints
    """
    if reset:
        from utils.checkpoint import CheckpointManager
        for project in projects:
            checkpoint = CheckpointManager(project)
            checkpoint.reset()
            logger.info(f"Reset checkpoint for {project}")
    
    scraper = JiraScraper(projects)
    stats = await scraper.scrape_all_projects()
    
    logger.info("=" * 60)
    logger.info("SCRAPING COMPLETED")
    logger.info(f"Total issues scraped: {stats['total_issues']}")
    logger.info(f"Total comments: {stats['total_comments']}")
    logger.info(f"Projects completed: {stats['projects_completed']}/{len(projects)}")
    logger.info(f"Errors encountered: {stats['errors']}")
    logger.info("=" * 60)


def run_transformer(projects: List[str]) -> None:
    """
    Run the transformer
    
    Args:
        projects: List of project keys to transform
    """
    transformer = JiraTransformer()
    stats = transformer.transform_all_projects(projects)
    
    logger.info("=" * 60)
    logger.info("TRANSFORMATION COMPLETED")
    logger.info(f"Issues transformed: {stats['issues_transformed']}")
    logger.info(f"Training examples generated: {stats['tasks_generated']}")
    logger.info(f"Errors encountered: {stats['errors']}")
    logger.info("=" * 60)
    
    # Generate statistics for each project
    logger.info("\nProject Statistics:")
    for project in projects:
        project_stats = transformer.generate_statistics(project)
        if project_stats:
            logger.info(f"\n{project}:")
            logger.info(f"  Total examples: {project_stats['total_examples']}")
            logger.info(f"  Task types: {project_stats['task_types']}")
            logger.info(f"  Avg input length: {project_stats['avg_input_length']:.1f} chars")
            logger.info(f"  Avg output length: {project_stats['avg_output_length']:.1f} chars")


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Apache Jira Issue Scraper and Transformer for LLM Training"
    )
    
    parser.add_argument(
        "--mode",
        choices=["scrape", "transform", "both"],
        default="both",
        help="Operation mode: scrape only, transform only, or both (default: both)"
    )
    
    parser.add_argument(
        "--projects",
        nargs="+",
        default=PROJECTS,
        help=f"Jira project keys to process (default: {PROJECTS})"
    )
    
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset checkpoints and start fresh scraping"
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 60)
    logger.info("APACHE JIRA SCRAPER & TRANSFORMER")
    logger.info("=" * 60)
    logger.info(f"Mode: {args.mode}")
    logger.info(f"Projects: {args.projects}")
    logger.info(f"Reset checkpoints: {args.reset}")
    logger.info("=" * 60)
    
    try:
        if args.mode in ["scrape", "both"]:
            logger.info("\n[PHASE 1] Starting scraping phase...")
            asyncio.run(run_scraper(args.projects, args.reset))
        
        if args.mode in ["transform", "both"]:
            logger.info("\n[PHASE 2] Starting transformation phase...")
            run_transformer(args.projects)
        
        logger.info("\n✓ All operations completed successfully!")
        
    except KeyboardInterrupt:
        logger.warning("\n\nOperation interrupted by user")
        logger.info("Progress has been saved. Run again to resume.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"\n✗ Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

