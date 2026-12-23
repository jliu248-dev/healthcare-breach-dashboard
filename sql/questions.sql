--q1 how many breach reports there are per year, how many of those poeple are affected
--q1 so we use select to pick the year, the amount of reports using count(*)
--number of people come from SUM. AS gives each column a name 
select report_year,
    count(*) as reports, 
    sum(individuals_affected) as people_affected 
-- FROM says which table to read 
from breaches 
-- GROUP BY report_year squashes it from one row into another row per year COUNT AND SUM 
-- then work inside each year 
GROUP BY report_year 
-- order by sorts oldest year first. this is the data behind the year chart 
order by report_year 

--Q2: How do breaches happen? Share of reports by the main type 
--Q2: Reports per main type. Line 12 divides each count by the total which the subquery
--in parenthesis works out at once and times 100. Thats the percent of all reports 
select main_type 
    count(*) as reports 
    round((100,0 * count(*)/select count(*) FROM breaches), 1)
-- from breaches table, one row per type, most common rows first 
from breaches 
group by main_type 
order by reports desc; 

--q3 Who gets hit? Reports and typical size by entity type 
--q3 per kind of organization: the number of reports, the average people 
-- affected (rounded) and the single biggest threas 
select entity_type 
    count (*)           As reports, 
    round (avg(individuals_affected)) as avg_people 
    MAX (individuals_affected)  as biggest 
-- the one row per kind, most reports first 
from breaches 
group by entity_type 
order by reports desc; 

-- Q4. Is hacking taking over? Hacking share of reports each year.
-- Q4. Per year: all reports, then the hacking reports (CASE gives 1 to a hacking
-- row and 0 to anything else, so SUM counts only hacking), then hacking as a
-- percent of that year.
SELECT report_year,
       COUNT(*) AS reports,
       SUM(CASE WHEN is_hacking = 1 THEN 1 ELSE 0 END) AS hacking_reports,
       ROUND(100.0 * SUM(CASE WHEN is_hacking = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS hacking_pct
-- One row per year, in year order. This is the  "is hacking taking over?"  answer.
FROM breaches
GROUP BY report_year
ORDER BY report_year;

--q5: how bad? the ten biggest breaches 
--q5: shows 5 columns sorts by people affected from the biggest down 
-- but the goal is to only keep the first ten 
select name, state, report_year, main_type, individuals_affected 
from breaches 
order by individuals_affected desc 
limit 10; 

--q6 Where was the data when hackers got it?
-- WHERE only keeps the hacking rows before counting, then groups by 
-- where the data was; this is the "where the data was chart"
from breaches 
where is hacking = 1 
group by main_location 
order by hacking_reports desc;

--q7 how often is the vendor(business associates) involved?
--q7 splits requests vendor into yes or no with each count and percent of all reports 
select business_associates_present, 
    count (*) from reports 
    round((100.0 * count(*) / select count(*) from breaches), 1)
from breaches 
group by business_associates_present;

