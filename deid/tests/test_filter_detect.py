#!/usr/bin/env python

import os
import shutil
import tempfile
import unittest

from deid.data import get_dataset
from deid.tests.common import get_file
from deid.utils import get_installdir


class TestFilterDetect(unittest.TestCase):
    def setUp(self):
        self.pwd = get_installdir()
        self.deidpath = os.path.abspath("%s/tests/resources/" % self.pwd)
        self.dataset = get_dataset("animals")
        self.tmpdir = tempfile.mkdtemp()
        print("\n######################START######################")

    def tearDown(self):
        shutil.rmtree(self.tmpdir)
        print("\n######################END########################")

    def test_filter_single_rule_false(self):
        """Test the DicomCleaner.detect to ensure a single rule evaluated to false detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_single_rule_false.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertFalse(out["flagged"])

    def test_filter_single_rule_true(self):
        """Test the DicomCleaner.detect to ensure a single rule evaluated to true detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_single_rule_true.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

    def test_filter_tag_number(self):
        """Test the DicomCleaner.detect to ensure numeric tag numbers can be used"""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_tag_number.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

    def test_filter_tag_number_same_as_keyword(self):
        """Test that a filter returns the same for a tag number as for the keyword"""
        from pydicom.dataset import Dataset

        from deid.dicom.filter import apply_filter

        dicom = Dataset()
        dicom.Modality = "CT"
        dicom.Rows = 512
        dicom.ImageType = ["ORIGINAL", "PRIMARY"]

        for keyword, tag, name, value, expected in [
            ("Modality", "0x00080060", "equals", "CT", True),
            ("Modality", "0x00080060", "equals", "MR", False),
            ("Modality", "0x00080060", "notequals", "CT", False),
            ("Modality", "0x00080060", "notequals", "MR", True),
            ("Modality", "0x00080060", "contains", "^C", True),
            ("Modality", "0x00080060", "contains", "Modality", False),
            ("Modality", "0x00080060", "notcontains", "CS", True),
            ("Rows", "0x00280010", "equals", "512", True),
            ("ImageType", "0x00080008", "contains", "PRIMARY", True),
            ("PatientID", "0x00100020", "equals", "1", False),
        ]:
            for field in (keyword, tag):
                with self.subTest(field=field, name=name, value=value):
                    self.assertEqual(apply_filter(dicom, field, name, value), expected)

    def test_filter_single_rule_innerop_false(self):
        """Test the DicomCleaner.detect to ensure a single rule with an inner operator evaluated to false detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_single_rule_innerop_false.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertFalse(out["flagged"])

    def test_filter_single_rule_innerop_true(self):
        """Test the DicomCleaner.detect to ensure a single rule with an inner operator evaluated to true detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_single_rule_innerop_true.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

    def test_filter_multiple_rule_innerop_false(self):
        """Test the DicomCleaner.detect to ensure multiple rules within a filter evaluated to false detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_rule_innerop_false.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertFalse(out["flagged"])

    def test_filter_multple_rule_innerop_true(self):
        """Test the DicomCleaner.detect to ensure multiple rules within a filter evaluated to true detects appropriately."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_rule_innerop_true.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

    def test_filter_multiple_two_filter_match(self):
        """Test the DicomCleaner.detect to ensure multiple detected filters are appropriately detected."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_two_filter_match.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

        matchgroups = set()

        for r in out["results"]:
            matchgroups.add(r["group"])

        self.assertIn("ShouldMatch1", matchgroups)
        self.assertIn("ShouldMatch2", matchgroups)

    def test_filter_multiple_zero_filter_match(self):
        """Test the DicomCleaner.detect to ensure multiple detected filters are appropriately not detected when they shouldn't match."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_zero_filter_match.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertFalse(out["flagged"])

        matchgroups = set()

        for r in out["results"]:
            matchgroups.add(r["group"])

        self.assertNotIn("ShouldNotMatch1", matchgroups)
        self.assertNotIn("ShouldNotMatch2", matchgroups)

    def test_filter_multiple_first_filter_match(self):
        """Test the DicomCleaner.detect to ensure multiple detected filters are appropriately detected."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_first_filter_match.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

        matchgroups = set()

        for r in out["results"]:
            matchgroups.add(r["group"])

        self.assertIn("ShouldMatch", matchgroups)
        self.assertNotIn("ShouldNotMatch", matchgroups)

    def test_filter_multiple_second_filter_match(self):
        """Test the DicomCleaner.detect to ensure multiple detected filters are appropriately detected."""
        from deid.dicom import DicomCleaner

        dicom_file = get_file(self.dataset)
        deid = os.path.join(self.deidpath, "filter_multiple_second_filter_match.dicom")

        client = DicomCleaner(output_folder=self.tmpdir, deid=deid)
        out = client.detect(dicom_file)
        self.assertTrue(out["flagged"])

        matchgroups = set()

        for r in out["results"]:
            matchgroups.add(r["group"])

        self.assertIn("ShouldMatch", matchgroups)
        self.assertNotIn("ShouldNotMatch", matchgroups)


if __name__ == "__main__":
    unittest.main()
