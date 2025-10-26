"""
Test script to verify system functionality
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scraper.jira_client import JiraClient
from utils.logger import logger
from config import JIRA_API_BASE


async def test_api_connectivity():
    """Test basic API connectivity"""
    print("Testing API connectivity...")
    
    try:
        async with JiraClient() as client:
            # Test server info endpoint
            result = await client._make_request("/serverInfo")
            
            if result:
                print(f"✓ Connected to Jira instance: {result.get('serverTitle', 'Unknown')}")
                print(f"  Version: {result.get('version', 'Unknown')}")
                return True
            else:
                print("✗ Failed to get server info")
                return False
                
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False


async def test_search_issues():
    """Test issue search functionality"""
    print("\nTesting issue search...")
    
    try:
        async with JiraClient() as client:
            # Search for a small set of issues
            result = await client.search_issues(
                jql="project = KAFKA",
                start_at=0,
                max_results=5
            )
            
            if result and "issues" in result:
                total = result.get("total", 0)
                issues = result.get("issues", [])
                print(f"✓ Found {total} total issues in KAFKA project")
                print(f"  Retrieved {len(issues)} issues in test query")
                
                if issues:
                    issue = issues[0]
                    print(f"  Sample issue: {issue.get('key')} - {issue.get('fields', {}).get('summary', 'N/A')}")
                
                return True
            else:
                print("✗ No issues found or invalid response")
                return False
                
    except Exception as e:
        print(f"✗ Search failed: {e}")
        return False


def test_checkpoint_system():
    """Test checkpoint functionality"""
    print("\nTesting checkpoint system...")
    
    try:
        from utils.checkpoint import CheckpointManager
        
        # Create test checkpoint
        checkpoint = CheckpointManager("TEST")
        checkpoint.update_progress(
            issues_scraped=100,
            last_issue_key="TEST-100",
            start_at=100
        )
        
        # Reload and verify
        checkpoint2 = CheckpointManager("TEST")
        
        if checkpoint2.state["issues_scraped"] == 100:
            print("✓ Checkpoint save/load working")
            
            # Clean up
            import os
            os.remove("checkpoints/TEST_checkpoint.json")
            return True
        else:
            print("✗ Checkpoint data mismatch")
            return False
            
    except Exception as e:
        print(f"✗ Checkpoint test failed: {e}")
        return False


def test_transformer():
    """Test data transformation"""
    print("\nTesting transformer...")
    
    try:
        from transformer.transformer import JiraTransformer
        
        # Create sample issue
        sample_issue = {
            "key": "TEST-1",
            "summary": "Sample issue for testing",
            "description": "This is a test issue to verify the transformer works correctly.",
            "status": "Open",
            "priority": "Major",
            "issuetype": "Bug",
            "labels": ["test"],
            "components": ["core"],
            "comments": []
        }
        
        transformer = JiraTransformer()
        examples = transformer._generate_training_examples(sample_issue)
        
        if examples and len(examples) > 0:
            print(f"✓ Transformer generated {len(examples)} training examples")
            print(f"  Task types: {set(ex['task_type'] for ex in examples)}")
            return True
        else:
            print("✗ Transformer produced no examples")
            return False
            
    except Exception as e:
        print(f"✗ Transformer test failed: {e}")
        return False


async def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("JIRA SCRAPER - SYSTEM TEST")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("API Connectivity", await test_api_connectivity()))
    results.append(("Issue Search", await test_search_issues()))
    results.append(("Checkpoint System", test_checkpoint_system()))
    results.append(("Transformer", test_transformer()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        return 0
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)

