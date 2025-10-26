#!/usr/bin/env python3
"""
Quick script to find Apache Jira projects with fewer issues
"""
import requests
import json

# List of Apache projects to check
# (You can find more at: https://issues.apache.org/jira/browse/)
PROJECTS_TO_CHECK = [
    # Popular projects
    "KAFKA", "SPARK", "AIRFLOW", "HADOOP", "HBASE", "CASSANDRA", "FLINK",
    # Medium projects
    "ARROW", "BEAM", "DRILL", "ZOOKEEPER", "AVRO", "PARQUET",
    # Potentially smaller projects
    "GROOVY", "TIKA", "WICKET", "SLING", "CALCITE", "PHOENIX",
    "ACCUMULO", "GEODE", "MADLIB", "RANGER", "KNOX", "ATLAS",
    "GOBBLIN", "GRIFFIN", "LIVY", "MAHOUT", "REEF", "SAMOA",
    "TAJO", "TEZ", "TWILL", "AMBARI", "BIGTOP", "BROOKLYN",
    "HELIX", "MESOS", "AURORA", "MYRIAD", "SLIDER", "SQOOP",
    "FLUME", "OOZIE", "PIG", "HIVE", "IMPALA", "KUDU",
    "CRUNCH", "WHIRR", "CHUKWA", "GIRAPH", "GORA", "MRQL"
]

def check_project_size(project_key):
    """
    Check how many issues a project has
    """
    url = "https://issues.apache.org/jira/rest/api/2/search"
    params = {
        "jql": f"project = {project_key}",
        "maxResults": 0  # We only want the count
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            total = data.get("total", 0)
            return total
        else:
            return None
    except Exception as e:
        print(f"Error checking {project_key}: {e}")
        return None

def main():
    print("=" * 70)
    print("Finding Apache Jira Projects by Size")
    print("=" * 70)
    print()
    
    results = []
    
    print("Checking projects... (this may take a minute)")
    for project in PROJECTS_TO_CHECK:
        total = check_project_size(project)
        if total is not None:
            results.append((project, total))
            status = "✓" if total < 1000 else "•"
            print(f"{status} {project:15} {total:>6,} issues")
        else:
            print(f"✗ {project:15} (not found or error)")
    
    # Sort by size
    results.sort(key=lambda x: x[1])
    
    print()
    print("=" * 70)
    print("SUMMARY: Projects with < 1000 issues")
    print("=" * 70)
    
    small_projects = [(p, t) for p, t in results if t < 1000]
    
    if small_projects:
        for project, total in small_projects:
            print(f"✓ {project:15} {total:>6,} issues")
        
        print()
        print("=" * 70)
        print("RECOMMENDED FOR QUICK TESTING:")
        print("=" * 70)
        print()
        print("# Very Small (< 100 issues, ~1-2 minutes)")
        for project, total in small_projects:
            if total < 100:
                print(f"  - {project:12} ({total:>4} issues)")
        
        print()
        print("# Small (100-500 issues, ~3-10 minutes)")
        for project, total in small_projects:
            if 100 <= total < 500:
                print(f"  - {project:12} ({total:>4} issues)")
        
        print()
        print("# Medium (500-1000 issues, ~10-20 minutes)")
        for project, total in small_projects:
            if 500 <= total < 1000:
                print(f"  - {project:12} ({total:>4} issues)")
    else:
        print("No projects found with < 1000 issues in the checked list.")
    
    print()
    print("=" * 70)
    print("To use these projects, update config.py:")
    print("=" * 70)
    print()
    print('PROJECTS = ["PROJECT1", "PROJECT2", "PROJECT3"]')
    print()

if __name__ == "__main__":
    main()

