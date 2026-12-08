
# CampusPulse - Complaint Intelligence Unit Tests

import unittest
from unittest.mock import patch

from .classification import classify_complaint
from .priority import detect_priority
from .complaint_intelligence import analyze_complaint


class TestComplaintClassification(unittest.TestCase):

    def test_wifi_complaint(self):
        result = classify_complaint(
            "Wi-Fi issue",
            "Internet is not working",
            "Library"
        )

        self.assertEqual(
            result["category"],
            "Connectivity & Internet"
        )

        self.assertEqual(
            result["department"],
            "IT Department"
        )

    def test_unknown_complaint(self):
        result = classify_complaint(
            "General issue",
            "Something is wrong",
            "Library"
        )

        self.assertEqual(
            result["category"],
            "Other / Unclassified"
        )

        self.assertEqual(result["category"], "Other / Unclassified")
        self.assertLess(result["confidence"], 0.35)


class TestPriorityDetection(unittest.TestCase):

    def test_critical_complaint(self):
        result = detect_priority("Fire in hostel")

        self.assertEqual(result["priority"], "Critical")

    def test_high_priority_complaint(self):
        result = detect_priority(
            "No water supply in the entire hostel"
        )

        self.assertEqual(result["priority"], "High")

    def test_low_priority_complaint(self):
        result = detect_priority(
            "Suggestion for new notice board"
        )

        self.assertEqual(result["priority"], "Low")


class TestComplaintIntegration(unittest.TestCase):

    @patch(
        "ml.complaint_intelligence.complaint_intelligence.find_similar_complaints"
    )
    def test_complete_analysis(self, mock_duplicates):

        mock_duplicates.return_value = {
            "duplicate_found": False,
            "possible_duplicates": []
        }

        result = analyze_complaint(
            title="Wi-Fi issue",
            description="Internet is not working in library",
            location="Library"
        )

        self.assertEqual(
            result["category"],
            "Connectivity & Internet"
        )

        self.assertEqual(
            result["department"],
            "IT Department"
        )

        self.assertEqual(result["priority"], "Medium")

        self.assertIn("confidence", result)
        self.assertIn("incident_id", result)
        self.assertFalse(result["duplicate_found"])

        mock_duplicates.assert_called_once()


if __name__ == "__main__":
    unittest.main()
