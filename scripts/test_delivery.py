"""Focused tests with fake I/O. The live smoke test covers the real adapters."""
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import MagicMock, patch
from uuid import uuid4
import json
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
import os

# These tests mock SQL and Redis operations, including in a fresh checkout.
os.environ.setdefault("DATABASE_URL", "postgresql://localhost/orderflow_test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/15")
<<<<<<< HEAD
=======
=======
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

from backend import kafka_producer as events
from consumers import order_consumer as worker


class DeliveryTests(TestCase):
    def setUp(self):
        self.row = dict(id=uuid4(), customer_id="CUST-1001", category="electronics",
                        status="Pending", created_at=datetime.now(timezone.utc),
                        processed_at=None, published=False, topic="orders.electronics")
        self.msg = MagicMock()
        self.msg.value.return_value = json.dumps(events.event(self.row, "created")).encode()
        self.msg.partition.return_value = 1
        self.msg.offset.return_value = 12

    def test_broker_failure_leaves_recoverable_publication(self):
        with patch.object(events, "engine"), patch.object(events, "locate", return_value=self.row), \
             patch.object(events, "publish", side_effect=RuntimeError("broker unavailable")), \
             patch.object(events, "update_order") as update:
            self.assertFalse(events.publish_pending(self.row["id"]))
            self.assertEqual(update.call_args.kwargs["err"], "broker unavailable")
            self.assertNotIn("published=true", update.call_args.args[2])

    def test_creation_routes_by_customer_and_saves_delivery_coordinates(self):
        with patch.object(events, "engine"), patch.object(events, "locate", return_value=self.row), \
             patch.object(events, "publish", return_value=(1,12)) as publish, \
             patch.object(events, "update_order") as update:
            self.assertTrue(events.publish_pending(self.row["id"]))
            topic, key, message = publish.call_args.args
            self.assertEqual((topic,key),("orders.electronics","CUST-1001"))
            self.assertEqual(message["order_id"],str(self.row["id"]))
            self.assertEqual(update.call_args.kwargs,{"p":1,"off":12})

    def test_replay_after_result_publish_failure_reuses_outcome(self):
        writes = []
        def save(conn,row,clause,**params):
            writes.append(clause)
            if "processed_at" in clause:
                self.row.update(status=params["s"],processed_at=datetime.now(timezone.utc))
            else:
                self.row.update(status="Processing")
        with patch.object(worker,"engine"), patch.object(worker,"locate",side_effect=lambda *a,**kw:self.row.copy()), \
             patch.object(worker,"update_order",side_effect=save), patch.object(worker,"best"), \
             patch.object(worker,"r",SimpleNamespace(hincrby=None)), patch.object(worker,"invalidate"), \
             patch.object(worker.time,"sleep"), patch.object(worker.random,"random",return_value=0.9) as draw, \
             patch.dict("os.environ",{"FAILURE_RATE":"0.02"}), \
             patch.object(worker,"publish",side_effect=[RuntimeError("broker unavailable"),(1,0)]) as publish:
            with self.assertRaises(RuntimeError):
                worker.process(self.msg,None)
            worker.process(self.msg,None)
            self.assertEqual(self.row["status"],"Completed")
            self.assertEqual(draw.call_count,1)
            self.assertEqual(len(writes),2)
            self.assertEqual(publish.call_args_list[0],publish.call_args_list[1])
            self.assertEqual(publish.call_args.args[0],"orders.completed")
            self.assertEqual(publish.call_args.args[1],self.row["id"])

if __name__=="__main__":
    main()
