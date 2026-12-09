import unittest

from scraper.services.sheets_service import SheetsService
from scraper.utils.helpers import seleccionar_cedulas_por_escuela


class SchoolSelectionTests(unittest.TestCase):
    def test_selects_unique_source_ids_matching_normalized_school(self):
        source_ids = ["123.456.789", "222222222", "123456789", "333333333"]
        target_rows = [
            ["Cedula", "Nombre Profesor", "Escuela"],
            ["123456789", "Docente A", "Medicina"],
            ["222222222", "Docente B", "Salud Pública"],
            ["333333333", "Docente C", "MEDICINA"],
        ]

        selected = seleccionar_cedulas_por_escuela(source_ids, target_rows, " medicina ")

        self.assertEqual(selected, ["123456789", "333333333"])

    def test_rejects_school_not_present_in_target(self):
        target_rows = [
            ["Cedula", "Nombre Profesor", "Escuela"],
            ["123456789", "Docente A", "Medicina"],
        ]

        with self.assertRaisesRegex(ValueError, "Escuelas disponibles: Medicina"):
            seleccionar_cedulas_por_escuela(["123456789"], target_rows, "Odontología")


class ReplaceRowsByCedulaTests(unittest.TestCase):
    def test_replaces_only_requested_ids_and_preserves_other_rows(self):
        class FakeWorksheet:
            def __init__(self):
                self.rows = [
                    ["Cedula", "Escuela"],
                    ["111111111", "Medicina"],
                    ["222222222", "Odontología"],
                    ["111111111", "Medicina"],
                ]
                self.id = 42
                self.spreadsheet = FakeSpreadsheet(self)

            def get_all_values(self):
                return [row[:] for row in self.rows]

        class FakeSpreadsheet:
            def __init__(self, worksheet):
                self.worksheet = worksheet

            def batch_update(self, body):
                rows = [row[:] for row in self.worksheet.rows]
                for request in body["requests"]:
                    if "deleteDimension" in request:
                        row_range = request["deleteDimension"]["range"]
                        del rows[row_range["startIndex"]:row_range["endIndex"]]
                    elif "appendCells" in request:
                        appended = [
                            [
                                cell["userEnteredValue"]["stringValue"]
                                for cell in row["values"]
                            ]
                            for row in request["appendCells"]["rows"]
                        ]
                        rows.extend(appended)
                self.worksheet.rows = rows

        service = object.__new__(SheetsService)
        worksheet = FakeWorksheet()
        service.obtener_hoja = lambda _name: worksheet

        service.reemplazar_filas_por_cedulas(
            "2027-1",
            ["111111111"],
            [["111111111", "Medicina actualizada"]],
        )

        self.assertEqual(
            worksheet.rows,
            [
                ["Cedula", "Escuela"],
                ["222222222", "Odontología"],
                ["111111111", "Medicina actualizada"],
            ],
        )

    def test_append_failure_keeps_existing_rows(self):
        class FakeWorksheet:
            def __init__(self):
                self.rows = [["Cedula"], ["111111111"]]
                self.id = 42
                self.spreadsheet = FakeSpreadsheet()

            def get_all_values(self):
                return [row[:] for row in self.rows]

        class FakeSpreadsheet:
            def batch_update(self, _body):
                raise RuntimeError("write failed")

        service = object.__new__(SheetsService)
        worksheet = FakeWorksheet()
        service.obtener_hoja = lambda _name: worksheet

        with self.assertRaisesRegex(RuntimeError, "write failed"):
            service.reemplazar_filas_por_cedulas(
                "2027-1",
                ["111111111"],
                [["111111111", "new"]],
            )

        self.assertEqual(worksheet.rows, [["Cedula"], ["111111111"]])

    def test_removes_old_rows_when_refreshed_cedula_has_no_activities(self):
        class FakeWorksheet:
            def __init__(self):
                self.rows = [
                    ["Cedula", "Escuela"],
                    ["111111111", "Medicina"],
                    ["222222222", "Odontología"],
                ]
                self.id = 42
                self.spreadsheet = FakeSpreadsheet(self)

            def get_all_values(self):
                return [row[:] for row in self.rows]

        class FakeSpreadsheet:
            def __init__(self, worksheet):
                self.worksheet = worksheet

            def batch_update(self, body):
                rows = [row[:] for row in self.worksheet.rows]
                for request in body["requests"]:
                    row_range = request.get("deleteDimension", {}).get("range")
                    if row_range:
                        del rows[row_range["startIndex"]:row_range["endIndex"]]
                self.worksheet.rows = rows

        service = object.__new__(SheetsService)
        worksheet = FakeWorksheet()
        service.obtener_hoja = lambda _name: worksheet

        service.reemplazar_filas_por_cedulas("2027-1", ["111111111"], [])

        self.assertEqual(
            worksheet.rows,
            [["Cedula", "Escuela"], ["222222222", "Odontología"]],
        )


if __name__ == "__main__":
    unittest.main()
