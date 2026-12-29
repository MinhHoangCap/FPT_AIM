{
  "feature_id": "ROB-QC-EDGE-01",
  "run_id": "run-mock-01",
  "decision": "FAIL",
  "summary": {
    "total_tests": 5,
    "passed": 4,
    "failed": 1
  },
  "bugs": [
    {
      "bug_id": "BUG-001",
      "severity": "HIGH",
      "assigned_to": "DEV_BE",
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