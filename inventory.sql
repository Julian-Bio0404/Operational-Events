-- ----------------------------
-- Indexes: OperationalEvent
-- ----------------------------

-- (license_id, event_timestamp DESC)
CREATE INDEX IF NOT EXISTS ix_evt_lic_ts
ON events_operationalevent (license_id, event_timestamp DESC);

-- (license_id, warehouse_id, event_timestamp DESC)
CREATE INDEX IF NOT EXISTS ix_evt_lic_wh_ts
ON events_operationalevent (license_id, warehouse_id, event_timestamp DESC);

-- (license_id, event_type, event_timestamp DESC)
CREATE INDEX IF NOT EXISTS ix_evt_lic_type_ts
ON events_operationalevent (license_id, event_type, event_timestamp DESC);

-- (license_id, item_id, event_timestamp DESC)
CREATE INDEX IF NOT EXISTS ix_evt_lic_item_ts
ON events_operationalevent (license_id, item_id, event_timestamp DESC);

-- ----------------------------
-- Indexes: InventoryMovement
-- ----------------------------

-- (license_id, warehouse_id, item_id)
CREATE INDEX IF NOT EXISTS ix_mov_lwi
ON events_inventorymovement (license_id, warehouse_id, item_id);

-- ----------------------------
-- View: inventory quantity
-- ----------------------------

SELECT
  license_id,
  warehouse_id,
  item_id,
  SUM(
    CASE movement_type
      WHEN 'in'  THEN quantity
      WHEN 'out' THEN -quantity
      ELSE 0
    END
  ) AS inventory_quantity
FROM events_inventorymovement
GROUP BY license_id, warehouse_id, item_id;
