SET TIME ZONE 'UTC';
CREATE TABLE IF NOT EXISTS intake_limit (id integer PRIMARY KEY CHECK(id=1), used bigint NOT NULL);
INSERT INTO intake_limit VALUES (1,0) ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS receipts (
 request_id text PRIMARY KEY, id uuid UNIQUE NOT NULL, created_at timestamptz NOT NULL,
 fingerprint text NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
 id uuid NOT NULL, created_at timestamptz NOT NULL, request_id text NOT NULL,
 customer_id text NOT NULL, product_name text NOT NULL, category text NOT NULL,
 quantity integer NOT NULL, unit_price numeric(12,2) NOT NULL,
 total_price numeric GENERATED ALWAYS AS (quantity*unit_price) STORED,
 region text NOT NULL, source_at timestamptz, status text DEFAULT 'Pending' NOT NULL,
 processed_at timestamptz, topic text NOT NULL, partition integer, kafka_offset bigint,
 consumer_id text, instance text NOT NULL, published boolean DEFAULT false NOT NULL,
 publish_error text, PRIMARY KEY(created_at,id)
) PARTITION BY RANGE(created_at);
CREATE INDEX IF NOT EXISTS order_status ON orders(status,created_at);
CREATE OR REPLACE FUNCTION ensure_month(d date) RETURNS void LANGUAGE plpgsql AS $$
DECLARE m date := date_trunc('month',d)::date;
 part text := 'orders_' || to_char(m,'YYYY_MM');
BEGIN
 IF to_regclass(part) IS NULL THEN
  PERFORM pg_advisory_xact_lock(48102);
  IF to_regclass(part) IS NULL THEN
   EXECUTE format('CREATE TABLE %I PARTITION OF orders FOR VALUES FROM (%L) TO (%L)',
     part, m::timestamp AT TIME ZONE 'UTC', (m+interval '1 month') AT TIME ZONE 'UTC');
  END IF;
 END IF;
END $$;
SELECT ensure_month(current_date);
SELECT ensure_month((current_date+interval '1 month')::date);
CREATE TABLE IF NOT EXISTS customers_demo(customer_id text PRIMARY KEY) PARTITION BY HASH(customer_id);
CREATE TABLE IF NOT EXISTS customers_h0 PARTITION OF customers_demo FOR VALUES WITH(modulus 2,remainder 0);
CREATE TABLE IF NOT EXISTS customers_h1 PARTITION OF customers_demo FOR VALUES WITH(modulus 2,remainder 1);
CREATE TABLE IF NOT EXISTS analytics (
 event_id text PRIMARY KEY, order_id uuid NOT NULL, topic text NOT NULL,
 partition integer NOT NULL, kafka_offset bigint NOT NULL, observer text NOT NULL,
 observed_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS analytics_order ON analytics(order_id);

