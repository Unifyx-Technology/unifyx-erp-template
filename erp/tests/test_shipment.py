"""用同一套出库契约检验参考实现及项目适配器。"""

import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

from erp.tests.reference import Command
from erp.tests.reference import build_adapter


class ShipmentContract(unittest.TestCase):
    def setUp(self):
        self.app = build_adapter()
        self.ship = Command("A", "operator-A", "D1", "ship", "req-1")
        self.reverse = replace(self.ship, action="reverse", key="req-2")

    def view(self, company="A"):
        return self.app.snapshot(company, f"reader-{company}")

    def submit(self, command):
        return self.app.execute(command, self.app.confirm(command))

    def test_company_scopes_documents_stock_and_idempotency(self):
        before = self.view("B")
        self.submit(self.ship)
        self.assertEqual(self.view("B"), before)
        other = replace(self.ship, company="B", actor="operator-B")
        self.submit(other)
        for company in ("A", "B"):
            result = self.view(company)
            self.assertEqual(result.stock, 2)
            self.assertEqual(len(result.entries), 1)
            self.assertEqual(result.entries[0].command.company, company)

    def test_read_write_and_replay_check_permissions(self):
        with self.assertRaises(PermissionError):
            self.app.snapshot("A", "reader-B")
        self.submit(self.ship)
        before = self.view()
        for actor in ("reader-A", "operator-B"):
            for key in ("req-1", "other"):
                forbidden = replace(self.ship, actor=actor, key=key)
                with self.assertRaises(PermissionError):
                    self.submit(forbidden)
        self.assertEqual(self.view(), before)

    def test_confirmation_is_required_and_bound_to_the_operation(self):
        before = self.view()
        with self.assertRaises(PermissionError):
            self.app.execute(self.ship, None)
        token = self.app.confirm(self.ship)
        for change in (
            {"document": "D2"},
            {"action": "reverse"},
            {"key": "x"},
            {"company": "B", "actor": "operator-B"},
        ):
            with self.assertRaises(PermissionError):
                self.app.execute(replace(self.ship, **change), token)
        self.assertEqual(self.view(), before)

    def test_only_approved_documents_can_ship_once(self):
        before = self.view()
        for invalid in (replace(self.ship, document="D0"), self.reverse):
            with self.assertRaises(ValueError):
                self.submit(invalid)
        self.assertEqual(self.view(), before)
        self.submit(self.ship)
        posted = self.view()
        self.assertEqual(posted.states["D1"], "shipped")
        with self.assertRaises(ValueError):
            self.submit(replace(self.ship, key="again"))
        self.assertEqual(self.view(), posted)

    def test_key_cannot_be_reused_for_a_different_operation(self):
        self.submit(self.ship)
        before = self.view()
        with self.assertRaises(ValueError):
            self.submit(replace(self.reverse, key=self.ship.key))
        self.assertEqual(self.view(), before)

    def race(self, first, second):
        start = Barrier(2, timeout=5)
        tokens = {cmd: self.app.confirm(cmd) for cmd in {first, second}}

        def attempt(command):
            start.wait()
            try:
                return self.app.execute(command, tokens[command])
            except ValueError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(attempt, (first, second)))

    def test_concurrent_retries_return_one_receipt(self):
        first, second = self.race(self.ship, self.ship)
        self.assertIsNotNone(first)
        self.assertEqual(first, second)
        self.assertEqual(self.view().entries, (first,))
        self.assertEqual(self.view().stock, 2)

    def test_competing_orders_cannot_oversell(self):
        other = replace(self.ship, document="D2", key="req-2")
        results = self.race(self.ship, other)
        self.assertEqual(results.count(None), 1)
        view = self.view()
        self.assertEqual(view.stock, 2)
        self.assertCountEqual(
            view.states.values(), ["draft", "approved", "shipped"]
        )
        self.assertEqual(len(view.entries), 1)
        self.assertEqual(view.total_cents, 5997)
        winner = view.entries[0].command
        self.assertIn(winner, (self.ship, other))
        pending = self.ship if winner == other else other
        self.assertEqual(view.states[pending.document], "approved")
        self.submit(replace(self.reverse, document=winner.document, key="undo"))
        self.assertEqual(self.submit(pending).command, pending)
        self.assertEqual(self.view().stock, 2)

    def test_reversal_preserves_original_and_reconciles(self):
        original = self.submit(self.ship)
        self.assertEqual(original.command, self.ship)
        self.assertEqual(original.quantity, -3)
        self.assertIs(type(original.cents), int)
        self.assertEqual(original.cents, 5997)
        self.assertEqual(self.view().total_cents, 5997)
        reversal = self.submit(self.reverse)
        view = self.view()
        self.assertEqual(view.entries, (original, reversal))
        self.assertEqual(reversal.reverses, original.command.key)
        self.assertEqual((reversal.quantity, reversal.cents), (3, -5997))
        self.assertEqual((view.stock, view.total_cents), (5, 0))
        self.assertEqual(view.states["D1"], "reversed")
        self.assertEqual(self.submit(self.reverse), reversal)
        self.assertEqual(self.view(), view)
        self.assertEqual(self.submit(self.ship), original)
        with self.assertRaises(ValueError):
            self.submit(replace(self.reverse, key="again"))
        self.assertEqual(self.view(), view)

    def test_failed_commit_leaves_no_partial_effect_and_can_retry(self):
        before = self.view()
        token = self.app.confirm(self.ship)
        self.app.fail_next_commit()
        with self.assertRaises(OSError):
            self.app.execute(self.ship, token)
        self.assertEqual(self.view(), before)
        receipt = self.app.execute(self.ship, token)
        self.assertEqual(self.view().entries, (receipt,))
        self.assertEqual(self.view().stock, 2)
