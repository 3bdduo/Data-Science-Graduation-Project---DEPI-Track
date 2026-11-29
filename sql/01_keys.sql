-- Run once, after db/load_data.py has loaded the tables.
USE dunnhumby;

-- Master customer table, built from the customers that have transactions.
INSERT INTO households (household_key)
SELECT DISTINCT household_key FROM transaction_data;

-- Indexes used by the views and the analytical queries.
CREATE INDEX idx_tx_hh_basket ON transaction_data (household_key, basket_id);
CREATE INDEX idx_tx_hh_day    ON transaction_data (household_key, day);
CREATE INDEX idx_tx_product   ON transaction_data (product_id);
CREATE INDEX idx_tx_day       ON transaction_data (day);
CREATE INDEX idx_cr_hh        ON coupon_redempt (household_key);
CREATE INDEX idx_cr_campaign  ON coupon_redempt (campaign);

-- Foreign keys.
ALTER TABLE transaction_data
  ADD CONSTRAINT fk_trans_hh   FOREIGN KEY (household_key) REFERENCES households(household_key),
  ADD CONSTRAINT fk_trans_prod FOREIGN KEY (product_id)    REFERENCES product(product_id);

ALTER TABLE hh_demographic
  ADD CONSTRAINT fk_demo_hh FOREIGN KEY (household_key) REFERENCES households(household_key);

ALTER TABLE campaign_table
  ADD CONSTRAINT fk_ct_hh   FOREIGN KEY (household_key) REFERENCES households(household_key),
  ADD CONSTRAINT fk_ct_camp FOREIGN KEY (campaign)      REFERENCES campaign_desc(campaign);

ALTER TABLE coupon
  ADD CONSTRAINT fk_coupon_camp FOREIGN KEY (campaign)   REFERENCES campaign_desc(campaign),
  ADD CONSTRAINT fk_coupon_prod FOREIGN KEY (product_id) REFERENCES product(product_id);

ALTER TABLE coupon_redempt
  ADD CONSTRAINT fk_cr_hh   FOREIGN KEY (household_key) REFERENCES households(household_key),
  ADD CONSTRAINT fk_cr_camp FOREIGN KEY (campaign)      REFERENCES campaign_desc(campaign);
