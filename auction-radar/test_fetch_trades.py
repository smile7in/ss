"""실행: python3 -m unittest (auction-radar 폴더에서). 인터넷과 인증키가 필요 없습니다."""
import datetime as dt
import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import fetch_trades as ft


def item(**kw):
    base = dict(aptNm="가단지", aptSeq="1", buildYear="2010", cdealType=" ", dealAmount=" 120,000", dealDay="5",
                dealMonth="12", dealYear="2026", dealingGbn="중개거래", excluUseAr="84.97", floor="7", umdNm="잠실동")
    base.update(kw)
    return "<item>" + "".join(f"<{k}>{v}</{k}>" for k, v in base.items()) + "</item>"


def page(items, total=None):
    return (f"<response><header><resultCode>000</resultCode></header><body><items>{''.join(items)}</items>"
            f"<totalCount>{len(items) if total is None else total}</totalCount></body></response>").encode()


def trade(date, price, area=84.97, region="sp"):
    return dict(date=date, price=price, area=area, floor="3", name="가단지", dong="잠실동", seq="1",
                built="2010", direct=False, region=region, code="11710")


class Tests(unittest.TestCase):
    def test_parse_drops_cancelled(self):
        total, count, rows = ft.parse_page(page([item(), item(cdealType="O")]))
        self.assertEqual((total, count, len(rows)), (2, 2, 1))
        self.assertEqual((rows[0]["price"], rows[0]["date"]), (120000, "2026-12-05"))

    def test_portal_error(self):
        body = ("<OpenAPI_ServiceResponse><cmmMsgHeader><returnAuthMsg>SERVICE_KEY_IS_NOT_REGISTERED_ERROR</returnAuthMsg>"
                "<returnReasonCode>30</returnReasonCode></cmmMsgHeader></OpenAPI_ServiceResponse>").encode()
        with self.assertRaisesRegex(ft.ApiError, "NOT_REGISTERED.*30"):
            ft.parse_page(body)

    def test_reads_every_page(self):
        pages = {1: page([item(), item(cdealType="O")], 3), 2: page([item()], 3)}
        self.assertEqual(len(ft.fetch_month(lambda c, m, p: pages[p], "11710", "202612")), 2)

    def test_incomplete_month_is_an_error(self):
        pages = {1: page([item()], 3), 2: page([], 3)}
        with self.assertRaises(ft.ApiError):
            ft.fetch_month(lambda c, m, p: pages[p], "11710", "202612")

    def test_regions(self):
        for args, want in {("11710", "잠실동"): "sp", ("11740", "고덕동"): "gd", ("41450", "망월동"): "hn", ("11710", "장지동"): "wr", ("41450", "학암동"): "wr",
                           ("41131", "신흥동"): "wr", ("41131", "태평동"): None, ("41135", "백현동"): "pg",
                           ("41135", "정자동"): "bd", ("11170", "이촌동"): "ys"}.items():
            self.assertEqual(ft.region_of(*args), want, args)

    def test_size_bands(self):
        self.assertEqual([ft.size_band(a) for a in (30, 59.9, 84.9, 114.8, 134.9, 244)], [0, 1, 2, 3, 4, 4])

    def test_dates(self):
        self.assertEqual(ft.month_list(dt.date(2026, 2, 1), 3), ["202512", "202601", "202602"])
        self.assertEqual(ft.months_before(dt.date(2026, 8, 31), 6), "2026-02-28")
        self.assertEqual(ft.months_before(dt.date(2026, 12, 24), 12), "2025-12-24")

    def test_six_month_median(self):
        data = ft.summarize([trade("2026-12-01", 100), trade("2026-07-01", 300), trade("2026-06-24", 200),
                             trade("2026-06-23", 9000)], dt.date(2026, 12, 24), False)
        home = data["homes"][0]
        self.assertEqual((home["m"], home["c"], len(home["t"])), (200, 3, 4))

    def test_dong_trend(self):
        other = {**trade("2026-12-03", 500), "dong": "가락동"}
        data = ft.summarize([trade("2026-12-01", 100), trade("2026-12-02", 300), other], dt.date(2026, 12, 24), False)
        self.assertEqual(data["dongs"]["sp"]["잠실동"][2], [[119, 100, 200, 300, 2]])
        self.assertEqual(data["dongs"]["sp"]["가락동"][2], [[119, 500, 500, 500, 1]])
        self.assertEqual(data["trend"]["sp"][2], [[119, 100, 300, 500, 3]])

    def test_key_never_in_error(self):
        err = urllib.error.HTTPError("https://x/?serviceKey=SECRET", 401, "no", {}, io.BytesIO())
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(ft.ApiError) as caught:
                ft.request_page("SECRET", "11710", "202612", 1)
        self.assertNotIn("SECRET", str(caught.exception))
        self.assertTrue(caught.exception.__suppress_context__)

    def test_rejected_key_is_explained(self):
        body = io.BytesIO(b"<a>SERVICE_KEY_IS_NOT_REGISTERED_ERROR</a><b>30</b>")
        err = urllib.error.HTTPError("https://x/", 403, "no", {}, body)
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaisesRegex(ft.ApiError, "인증키가 틀렸거나"):
                ft.request_page("SECRET", "11710", "202612", 1)

    def test_key_from_file(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict("os.environ", {ft.KEY_NAME: ""}):
            path = Path(folder) / "인증키.txt"
            with mock.patch.object(ft, "KEY_FILE", path):
                self.assertEqual(ft.read_key(), "")
                path.write_text("\ufeffab+c==\r\n", encoding="utf-8")
                self.assertEqual(ft.read_key(), "ab+c==")

    def test_both_key_shapes_send_the_same(self):
        sent = []
        def fake(url, timeout):
            sent.append(url)
            return io.BytesIO(b"ok")
        with mock.patch("urllib.request.urlopen", side_effect=fake):
            ft.request_page("a+b/c==", "11710", "202612", 1)
            ft.request_page("a%2Bb%2Fc%3D%3D", "11710", "202612", 1)
        self.assertEqual(sent[0], sent[1])


if __name__ == "__main__":
    unittest.main()
