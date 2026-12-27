{
  "feature_id": "HO-QC-002",
  "run_id": "run-mock-01",
  "decision": "PASS",
  "summary": {
    "total_tests": 5,
    "passed": 4,
    "failed": 1
  },
  "bugs": [
    {
      "bug_id": "BUG-001",
      "severity": "LOW",
      "assigned_to": "DEV_FE",
      "ac_ref": "AC-01.1",
      "title": "Mock bug",
      "steps_to_reproduce": [
        "Run pytest"
      ],
      "expected": "Pass",
      "actual": "Fail",
      "evidence_log": "FAILED test_mock"
    }
  ]
}