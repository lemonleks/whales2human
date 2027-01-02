"""Reconstruct T-5354 independently with SQL windows and a ranked join."""

import sys
from pathlib import Path

import duckdb

folder = Path(sys.argv[1])
db = duckdb.connect()
db.read_csv(str(folder / "cases.csv")).create_view("actual")
for site in ("WIL2018-504", "HAT2019-378"):
    for name in ("whales", "recordings", "slow"):
        db.read_csv(f"experiments/whale-minutes/{name}/{site}.csv.gz").create_view(
            name, replace=True
        )
    db.read_parquet(str(folder / f"{site}.parquet")).create_view("marks", replace=True)
    db.execute(f"""
        create or replace temp table tracks as
        with flags as (
            select w.*, left(recording,8) as d,
                   coalesce(uneven>=8 and power>=6,false) as propeller
            from whales w join 'experiments/whale-minutes/beats.csv.gz'
            using(recording,whale) where recorder='{site}'
        )
        select flags.*, kind,
            avg((pulses is not null)::int) filter(where not propeller)
                over(partition by d) as share
        from flags join 'experiments/whale-minutes/days.csv'
        on day::varchar=d and recorder='{site}'
    """)
    assert (
        db.sql("select count(*) from tracks").fetchall()[0]
        == db.sql("select count(*) from whales").fetchall()[0]
    )
    print(
        site,
        "propellers",
        db.sql("select count(*) from tracks where propeller").fetchall()[0][0],
    )
    assert not db.sql("""
        select * from tracks where (propeller and uneven<10)
        or (kind='sperm' and coalesce(share,0)<0.15)
    """).fetchall()

    db.execute(f"""
        create or replace temp table expected as
        with clicks as (
            select recording, whale, w.loud>=20 as strong,
                   round_even(m.second::double*16000,0)::bigint t,
                   round_even(m.loud::double*10,0)::int v
            from marks m join tracks w using(recording,whale)
            join recordings using(recording)
            anti join slow using(recording)
            where not echo and kind='sperm' and fit>=70 and steady>=60
            and uneven>=0.5 and uneven<10
            and strptime(recording,'%Y%m%dT%H%M%SZ') + seconds * interval 1 second
                < strptime(d,'%Y%m%d') + interval 1 day
        ), flanks as (
            select *, lag(t) over s as a, lead(t) over s as b,
                   lag(v) over s as l, lead(v) over s as r
            from clicks window s as (partition by recording, whale order by t)
        ), eligible as (
            select *, (t-a)-(b-t) as x, b-a as span, (l+r)/2 as level
            from flanks where t-a between 5600 and 16000 and b-t between 5600 and 16000
        ), matched as (
            select q.recording, q.whale, q.strong, q.t, q.x, c.t as u, c.x as y
            from eligible q left join eligible c
            on q.recording=c.recording and q.whale=c.whale
            and (q.a>c.b or q.b<c.a) and abs(q.t-c.t)<=320000
            and 10*c.span between 9*q.span and 11*q.span
            and abs(c.level-q.level)<=40
            and c.v between c.l-20 and c.l+20 and c.v between c.r-20 and c.r+20
            where q.v<=q.l-30 and q.v<=q.r-30
            qualify row_number() over(partition by q.recording,q.whale,q.t
                                     order by abs(q.t-c.t),c.t)=1
        )
        select '{site}' as site, screen, recording, whale, t, x, u, y
        from matched cross join (values ('all'), ('loud')) s(screen)
        where strong or screen='all'
    """)
    for left, right in (("expected", "actual"), ("actual", "expected")):
        diff = db.sql(f"""
            select * from {left} where site='{site}' except all
            select * from {right} where site='{site}'
        """).fetchall()
        if diff:
            raise ValueError(diff[:3])
    print(
        db.sql("""
        with daily as (
            select screen, left(recording,8) as day, count(*) n, count(u) pairs,
                   avg(greatest(-800,least(x,800))-greatest(-800,least(y,800)))
                       filter(where y is not null)/32 as delta
            from expected group by all
        )
        select screen, sum(n), sum(pairs), count(delta), round(avg(delta),5)
        from daily group by screen order by screen
    """).fetchall()
    )
