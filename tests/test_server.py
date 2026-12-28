import unittest

from persian_mcp_server.server import handle_request
from persian_mcp_server.utils import (
    convert_currency,
    gregorian_to_jalali,
    jalali_to_gregorian,
    normalize_persian_text,
    number_to_persian_words,
    validate_iran_iban,
    validate_iran_national_code,
)


class TestPersianMCPServer(unittest.TestCase):
    def test_date_roundtrip(self):
        jy, jm, jd = gregorian_to_jalali(2026, 3, 21)
        self.assertEqual((jy, jm, jd), (1405, 1, 1))
        self.assertEqual(jalali_to_gregorian(1405, 1, 1), (2026, 3, 21))

    def test_national_code(self):
        self.assertTrue(validate_iran_national_code("0013542419"))
        self.assertTrue(validate_iran_national_code("۰۰۱۳۵۴۲۴۱۹"))
        self.assertFalse(validate_iran_national_code("1111111111"))
        self.assertFalse(validate_iran_national_code("12345"))

    def test_iban(self):
        self.assertTrue(validate_iran_iban("IR062960000000100324200001"))
        self.assertFalse(validate_iran_iban("IR000000000000000000000000"))

    def test_normalize(self):
        self.assertEqual(normalize_persian_text("كتابِ يزد ۱۲۳"), "کتاب یزد 123")

    def test_words_and_currency(self):
        self.assertEqual(number_to_persian_words(0), "صفر")
        self.assertEqual(number_to_persian_words(250000), "دویست و پنجاه هزار")
        res = convert_currency(15000, "toman")
        self.assertEqual(res["rial"], 150000)

    def test_mcp_protocol(self):
        init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "persian-mcp-server")
        list_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertGreaterEqual(len(list_resp["result"]["tools"]), 8)
        call_resp = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "gregorian_to_jalali",
                    "arguments": {"year": 2026, "month": 3, "day": 21},
                },
            }
        )
        self.assertFalse(call_resp["result"]["isError"])
        self.assertIn("1405/01/01", call_resp["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
