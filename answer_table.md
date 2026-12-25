# Zippto Night Owl: answer table

| # | Answer |
|---|---|
| 1 | 316,981 |
| 2 | 1. Bengaluru ₹3,21,23,772; 2. Mumbai ₹2,91,64,027; 3. Gurugram ₹1,70,17,372; 4. Hyderabad ₹1,68,15,853 |
| 3 | 16.89% (29,343 of 173,726) |
| 4 | Night ₹475.08; day ₹575.30 |
| 5 | Night 80.31%; day 66.58% |
| 6 | Night −₹21.52; day ₹97.17 (if refunded margin is also deducted: −₹24.36; ₹94.88) |
| 7 | Hyderabad, −₹52.14 (Gurugram is close at −₹50.65) |
| 8 | 85.72% (7,687 of 8,968) |
| 9 | Night 2.72%; day 1.81% |
| 10 | 3,702 |
| 11 | 102,224 |
| 12 | Free delivery 0.747; control 0.650; lift +14.85% |

## Cleaning and setup (run first, MySQL 8)

```sql
-- Zippto Night Owl (MySQL 8)
-- change the folder path below to where you extracted the dataset
-- needs: SET GLOBAL local_infile = 1;  (see note at the end of the chat)

create database if not exists zippto;
use zippto;

drop view if exists launch, order_margin, store_cost;
drop table if exists raw, stores, rider, exp, dedup, clean, refunds, orders;

-- step 1: load the files. orders columns as text first because the dates are mixed
create table raw (
    order_id varchar(20), customer_id varchar(10), store_id varchar(10), rider_id varchar(10),
    city varchar(20), created_at varchar(25), source_system varchar(15), status varchar(15),
    gmv varchar(15), discount varchar(15), delivery_fee varchar(10), promo_code varchar(15),
    promised_minutes varchar(10), delivered_minutes varchar(10), is_test varchar(10)
);
create table stores (store_id varchar(10), city varchar(20), night_enabled varchar(10));
create table rider (hour int, rider_cost_per_order double);
create table exp (customer_id varchar(10), experiment_group varchar(20), assigned_at date);

load data local infile 'C:/zippto/orders.csv' into table raw
fields terminated by ',' lines terminated by '\n' ignore 1 lines;
load data local infile 'C:/zippto/stores.csv' into table stores
fields terminated by ',' lines terminated by '\n' ignore 1 lines;
load data local infile 'C:/zippto/cost_rider_by_hour.csv' into table rider
fields terminated by ',' lines terminated by '\n' ignore 1 lines;
load data local infile 'C:/zippto/experiment_assignment.csv' into table exp
fields terminated by ',' lines terminated by '\n' ignore 1 lines;

-- step 2: remove duplicates (keep one row for each order_id)
create table dedup as
select * from (
    select raw.*, row_number() over (partition by order_id order by source_system) as rn
    from raw
) t
where rn = 1;

-- step 3: fix city names and convert UTC to IST (+5:30)
create table clean as
select order_id, customer_id, store_id, status, is_test,
    case
        when lower(trim(city)) in ('bengaluru','bangalore','blr') then 'Bengaluru'
        when lower(trim(city)) in ('mumbai','bombay') then 'Mumbai'
        when lower(trim(city)) in ('gurugram','gurgaon') then 'Gurugram'
        when lower(trim(city)) in ('hyderabad','hyd') then 'Hyderabad'
    end as city,
    case
        when created_at like '%Z'
            then str_to_date(created_at, '%Y-%m-%dT%H:%i:%sZ') + interval 330 minute
        else str_to_date(created_at, '%Y-%m-%d %H:%i:%s')
    end as ist_time,
    cast(gmv as decimal(12,2)) as gmv,
    cast(discount as decimal(12,2)) as discount,
    cast(delivery_fee as decimal(12,2)) as delivery_fee,
    cast(promised_minutes as decimal(12,2)) as promised_minutes,
    cast(nullif(delivered_minutes, '') as decimal(12,2)) as delivered_minutes
from dedup;

-- step 4: refunds are separate rows with -R in the id, amount is negative
create table refunds as
select replace(order_id, '-R', '') as order_id, -sum(gmv) as refund_amt
from clean
where status = 'REFUNDED'
group by replace(order_id, '-R', '');

-- indexes so the joins run fast
alter table refunds add index (order_id(20));

-- step 5: final table (delivered, not test)
create table orders as
select c.*,
    coalesce(r.refund_amt, 0) as refund_amt,
    case when hour(c.ist_time) < 4 then 'night' else 'day' end as day_night
from clean c
left join refunds r on c.order_id = r.order_id
where c.status = 'DELIVERED' and c.is_test like 'False%';

create or replace view launch as
select * from orders where ist_time >= '2026-09-28 00:00:00';

-- margin for each order before store cost
create or replace view order_margin as
select l.city, l.day_night,
    0.22 * (l.gmv - l.discount) + l.delivery_fee - r.rider_cost_per_order - 7 as margin
from launch l
join rider r on hour(l.ist_time) = r.hour;

-- night store cost: 2300 per store per night, 56 nights (28 Sep to 22 Nov)
-- counted even if the store got no orders that night
create or replace view store_cost as
select city, count(*) * 56 * 2300 as cost
from stores
where night_enabled like 'True%'
group by city;
```

## Q1: 316,981

```sql
select count(*) as delivered_orders from orders;
```

## Q2: 1. Bengaluru ₹3,21,23,772; 2. Mumbai ₹2,91,64,027; 3. Gurugram ₹1,70,17,372; 4. Hyderabad ₹1,68,15,853

```sql
select city, round(sum(gmv - refund_amt), 2) as net_gmv
from launch
group by city
order by net_gmv desc;
```

## Q3: 16.89% (29,343 of 173,726)

```sql
select round(100.0 * sum(case when day_night = 'night' then 1 else 0 end) / count(*), 2) as night_pct
from launch;
```

## Q4: Night ₹475.08; day ₹575.30

```sql
select day_night,
    round(avg(gmv), 2) as aov,
    round(100.0 * sum(case when delivered_minutes <= promised_minutes then 1 else 0 end) / count(*), 2) as on_time_pct,
    round(100 * sum(refund_amt) / sum(gmv), 2) as refund_rate
from launch
group by day_night;
```

## Q5: Night 80.31%; day 66.58%

```sql
select day_night,
    round(avg(gmv), 2) as aov,
    round(100.0 * sum(case when delivered_minutes <= promised_minutes then 1 else 0 end) / count(*), 2) as on_time_pct,
    round(100 * sum(refund_amt) / sum(gmv), 2) as refund_rate
from launch
group by day_night;
```

## Q6: Night −₹21.52; day ₹97.17 (if refunded margin is also deducted: −₹24.36; ₹94.88)

```sql
select day_night,
    round((sum(margin) - case when day_night = 'night'
        then (select sum(cost) from store_cost) else 0 end) / count(*), 2) as margin_per_order
from order_margin
group by day_night;
```

## Q7: Hyderabad, −₹52.14 (Gurugram is close at −₹50.65)

```sql
select m.city, round((sum(m.margin) - s.cost) / count(*), 2) as night_margin_per_order
from order_margin m
join store_cost s on m.city = s.city
where m.day_night = 'night'
group by m.city, s.cost
order by night_margin_per_order;
```

## Q8: 85.72% (7,687 of 8,968)

```sql
with night_cust as (
    select customer_id, count(*) as night_orders
    from launch
    where day_night = 'night'
    group by customer_id
)
select round(100.0 * sum(case when night_orders >= 2 then 1 else 0 end) / count(*), 2) as repeat_rate
from night_cust;
```

## Q9: Night 2.72%; day 1.81%

```sql
select day_night,
    round(avg(gmv), 2) as aov,
    round(100.0 * sum(case when delivered_minutes <= promised_minutes then 1 else 0 end) / count(*), 2) as on_time_pct,
    round(100 * sum(refund_amt) / sum(gmv), 2) as refund_rate
from launch
group by day_night;
```

## Q10: 3,702

```sql
select (select count(*) from raw) - (select count(*) from dedup) as duplicates_removed;
```

## Q11: 102,224

```sql
select count(*) as utc_rows from raw where created_at like '%Z';
```

## Q12: Free delivery 0.747; control 0.650; lift +14.85%

```sql
with night_cust as (
    select customer_id, count(*) as night_orders
    from launch
    where day_night = 'night'
    group by customer_id
),
grp as (
    select e.experiment_group,
        sum(coalesce(n.night_orders, 0)) * 1e0 / count(*) as per_user
    from exp e
    left join night_cust n on e.customer_id = n.customer_id
    group by e.experiment_group
)
select f.per_user as free_delivery, c.per_user as control,
    round(100 * (f.per_user / c.per_user - 1), 2) as lift_pct
from grp f, grp c
where f.experiment_group = 'free_delivery' and c.experiment_group = 'control';
```
