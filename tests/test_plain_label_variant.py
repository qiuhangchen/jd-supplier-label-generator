import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from openpyxl import Workbook

from gui_app import (
    SupplierLabelGeneratorWindow,
    get_label_sheet_columns,
    unique_label_output_path,
)


class PlainLabelVariantTests(unittest.TestCase):
    def test_export_with_optional_sn_column(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "外仓库配货表"
        sheet.append(["商品编号", "SN码", "玩具店铺", "编号"])
        sheet.append([100462741306, "/", "外星人", "83.JD-DB17（太阳能遥控车)"])
        sheet.append([100462741307, "NB120261211001", "外星人", "84.遥控车"])
        sheet.append([100462741308, "invalid", "外星人", "85.遥控车"])
        app = SimpleNamespace(
            current_excel_workbook=workbook,
            sheet_mapping={"玩具": {"外星人": [sheet.title]}},
            parse_sn=lambda sn: SupplierLabelGeneratorWindow.parse_sn(None, sn),
            show_export_summary=Mock(),
        )

        with tempfile.TemporaryDirectory() as directory:
            SupplierLabelGeneratorWindow.generate_labels_from_workbook(
                app, directory, "玩具", "1211", "2026"
            )
            folder = Path(directory) / "外星人"
            self.assertEqual(
                {file.name for file in folder.iterdir()},
                {"83.JD-DB17（太阳能遥控车).pld", "84.遥控车.pld"},
            )
            self.assertIn(b"100462741306", (folder / "83.JD-DB17（太阳能遥控车).pld").read_bytes())
            sn_label = (folder / "84.遥控车.pld").read_bytes()
            self.assertIn(b"NB120261211001", sn_label)
            self.assertNotIn(b"6900000000000", sn_label)

        app.show_export_summary.assert_called_once_with(
            3, 2, {}, ["100462741308（SN码格式不正确）"]
        )

    def test_detects_variant_without_69_and_sn_columns(self):
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.append(["商品编号", "玩具店铺", "编号", "合计"])

        self.assertEqual(
            get_label_sheet_columns(worksheet),
            {"sku": 1, "brand": 2, "number": 3},
        )

    def test_duplicate_number_uses_incrementing_suffix(self):
        with tempfile.TemporaryDirectory() as folder:
            first = Path(unique_label_output_path(folder, "9.SG216PRO"))
            first.touch()
            second = Path(unique_label_output_path(folder, "9.SG216PRO"))
            second.touch()
            third = Path(unique_label_output_path(folder, "9.SG216PRO"))

            self.assertEqual(first.name, "9.SG216PRO.pld")
            self.assertEqual(second.name, "9.SG216PRO_2.pld")
            self.assertEqual(third.name, "9.SG216PRO_3.pld")

    def test_default_sheet_settings_no_longer_include_propeller_mapping(self):
        mapping = SupplierLabelGeneratorWindow.init_sheet_mapping(None)
        self.assertEqual(set(mapping), {"3C", "玩具"})


if __name__ == "__main__":
    unittest.main()
