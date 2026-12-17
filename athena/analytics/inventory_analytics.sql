SELECT product_id, warehouse_id, available_quantity, reserved_quantity
FROM enterprise_silver.silver_inventory
WHERE available_quantity <= 10
ORDER BY available_quantity;
