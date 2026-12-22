import unittest

from api.models.lending import LendingUserOperationList


class LendingUserOperationModelTest(unittest.TestCase):
    """The response model must keep the queue fields the indexer writes,
    which the dapp needs to show queued and failed operations."""

    def test_queue_fields_are_returned(self):
        rows = [
            {"_id": "a", "hash": "0x1", "eventName": "Borrow", "status": 0, "operId": 7,
             "extra": {"operType": 1, "amount": "5"}},
            {"_id": "b", "hash": "0x2", "eventName": "Borrow", "status": -1, "operId": 8,
             "errorHash": "0x3", "reason": "0xdeadbeef"},
            {"_id": "c", "hash": "0x4", "eventName": "Deposit", "status": 1},
        ]
        dumped = LendingUserOperationList(rows=rows, count=3, total=3).model_dump(by_alias=True)["rows"]

        self.assertEqual([row["status"] for row in dumped], [0, -1, 1])
        self.assertEqual(dumped[0]["operId"], 7)
        self.assertEqual(dumped[1]["errorHash"], "0x3")
        self.assertEqual(dumped[1]["reason"], "0xdeadbeef")

    def test_rows_without_queue_fields(self):
        dumped = LendingUserOperationList(rows=[{"_id": "a", "hash": "0x1"}]).model_dump()["rows"][0]
        self.assertIsNone(dumped["status"])
        self.assertIsNone(dumped["operId"])


if __name__ == "__main__":
    unittest.main()
