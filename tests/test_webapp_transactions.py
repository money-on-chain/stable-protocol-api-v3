import asyncio
import importlib
import os
import unittest
from unittest import mock

import api.routers.webapp as webapp


class FakeCursor:

    def collation(self, _):
        return self

    def sort(self, *_):
        return self

    def skip(self, _):
        return self

    def limit(self, _):
        return self

    async def to_list(self, _):
        return []


class FakeCollection:

    def __init__(self):
        self.filters = []

    def find(self, query_filter):
        self.filters.append(query_filter)
        return FakeCursor()

    async def count_documents(self, query_filter, **_):
        self.filters.append(query_filter)
        return 0


class FakeDb:

    def __init__(self):
        self.transactions = FakeCollection()

    def __getitem__(self, name):
        assert name == "Transaction"
        return self.transactions


ADDRESS = "0x0000000000000000000000000000000000000001"
VENDOR = "0x00000000000000000000000000000000000000aa"
SPLITTER = "0x00000000000000000000000000000000000000bb"
LENDING_MANAGER = "0xe20cCBe0dFFDA9bAA184800173D42f9BB2b47dCc"
OTHER = "0x00000000000000000000000000000000000000cc"


def reload_webapp(env):
    with mock.patch.dict(os.environ, env, clear=False):
        for key in ("VENDOR_ADDRESS", "COMMISSION_SPLITTER_V2",
                    "OPERATIONS_BLACKLIST"):
            if key not in env:
                os.environ.pop(key, None)
        return importlib.reload(webapp)


def excluded_in_query(module):
    db = FakeDb()

    async def get_db():
        return db

    with mock.patch.object(module, "get_db", get_db):
        asyncio.run(module.transactions_list(address=ADDRESS, token=None,
                                             limit=20, skip=0, format=None))
    filters = db.transactions.filters
    assert len(filters) == 2 and filters[0] is filters[1]
    return filters[0]["otherAddress"]["$not"]["$in"]


class OperationsBlacklistTests(unittest.TestCase):

    def tearDown(self):
        importlib.reload(webapp)

    def test_blacklisted_addresses_are_excluded_with_protocol_contracts(self):
        module = reload_webapp({
            "VENDOR_ADDRESS": VENDOR,
            "COMMISSION_SPLITTER_V2": SPLITTER,
            "OPERATIONS_BLACKLIST": f" {LENDING_MANAGER} ,{OTHER},, ",
        })
        self.assertEqual(excluded_in_query(module),
                         [VENDOR, SPLITTER, LENDING_MANAGER, OTHER])

    def test_without_blacklist_only_protocol_contracts_are_excluded(self):
        module = reload_webapp({
            "VENDOR_ADDRESS": VENDOR,
            "COMMISSION_SPLITTER_V2": SPLITTER,
        })
        self.assertEqual(module.OPERATIONS_BLACKLIST, [])
        self.assertEqual(excluded_in_query(module), [VENDOR, SPLITTER])

    def test_empty_blacklist_value_adds_nothing(self):
        module = reload_webapp({
            "VENDOR_ADDRESS": VENDOR,
            "COMMISSION_SPLITTER_V2": SPLITTER,
            "OPERATIONS_BLACKLIST": "",
        })
        self.assertEqual(excluded_in_query(module), [VENDOR, SPLITTER])


if __name__ == "__main__":
    unittest.main()
