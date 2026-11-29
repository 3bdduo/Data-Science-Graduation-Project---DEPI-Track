-- Creates the dunnhumby database and its tables.
-- Safe to re-run: it drops the views and tables, not the whole database.
CREATE DATABASE IF NOT EXISTS dunnhumby;
USE dunnhumby;

DROP VIEW IF EXISTS customer_department_view;
DROP VIEW IF EXISTS customer_view;
DROP TABLE IF EXISTS transaction_data;
DROP TABLE IF EXISTS coupon_redempt;
DROP TABLE IF EXISTS coupon;
DROP TABLE IF EXISTS campaign_table;
DROP TABLE IF EXISTS campaign_desc;
DROP TABLE IF EXISTS hh_demographic;
DROP TABLE IF EXISTS households;
DROP TABLE IF EXISTS product;

CREATE TABLE households (
  household_key  INT  NOT NULL,
  PRIMARY KEY (household_key)
);

CREATE TABLE product (
  product_id            INT          NOT NULL,
  manufacturer          INT          NOT NULL,
  department            VARCHAR(30)  NOT NULL,
  brand                 VARCHAR(20)  NOT NULL,
  commodity_desc        VARCHAR(60)  NOT NULL,
  sub_commodity_desc    VARCHAR(60)  NOT NULL,
  curr_size_of_product  VARCHAR(20)  NULL,
  is_non_merch          TINYINT      NOT NULL,
  PRIMARY KEY (product_id)
);

CREATE TABLE hh_demographic (
  household_key        INT          NOT NULL,
  age_desc             VARCHAR(20)  NOT NULL,
  marital_status       VARCHAR(20)  NOT NULL,
  income_desc          VARCHAR(30)  NOT NULL,
  homeowner_desc       VARCHAR(30)  NOT NULL,
  hh_comp_desc         VARCHAR(40)  NOT NULL,
  household_size_desc  VARCHAR(10)  NOT NULL,
  kid_category_desc    VARCHAR(20)  NOT NULL,
  PRIMARY KEY (household_key)
);

CREATE TABLE campaign_desc (
  campaign       INT          NOT NULL,
  description    VARCHAR(10)  NOT NULL,
  start_day      SMALLINT     NOT NULL,
  end_day        SMALLINT     NOT NULL,
  duration_days  SMALLINT     NOT NULL,
  PRIMARY KEY (campaign)
);

CREATE TABLE campaign_table (
  description    VARCHAR(10)  NOT NULL,
  household_key  INT          NOT NULL,
  campaign       INT          NOT NULL,
  PRIMARY KEY (household_key, campaign)
);

CREATE TABLE coupon (
  coupon_upc  BIGINT  NOT NULL,
  product_id  INT     NOT NULL,
  campaign    INT     NOT NULL,
  PRIMARY KEY (coupon_upc, product_id, campaign)
);

CREATE TABLE coupon_redempt (
  redempt_id     INT       NOT NULL AUTO_INCREMENT,
  household_key  INT       NOT NULL,
  day            SMALLINT  NOT NULL,
  coupon_upc     BIGINT    NOT NULL,
  campaign       INT       NOT NULL,
  PRIMARY KEY (redempt_id)
);

CREATE TABLE transaction_data (
  transaction_id     BIGINT         NOT NULL AUTO_INCREMENT,
  household_key      INT            NOT NULL,
  basket_id          BIGINT         NOT NULL,
  day                SMALLINT       NOT NULL,
  product_id         INT            NOT NULL,
  quantity           INT            NOT NULL,
  sales_value        DECIMAL(8,2)   NOT NULL,
  store_id           INT            NOT NULL,
  retail_disc        DECIMAL(8,2)   NOT NULL,
  trans_time         SMALLINT       NOT NULL,
  week_no            SMALLINT       NOT NULL,
  coupon_disc        DECIMAL(8,2)   NOT NULL,
  coupon_match_disc  DECIMAL(8,2)   NOT NULL,
  is_zero_sales      TINYINT        NOT NULL,
  is_qty_outlier     TINYINT        NOT NULL,
  trans_hour         TINYINT        NOT NULL,
  PRIMARY KEY (transaction_id)
);
