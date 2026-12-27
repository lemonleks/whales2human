# The three cases of the page, small enough to read. Rscript test-check-days.R
source("check-days.R")
deployments <- tibble(
  analysis_id = c("DESK", "FINE", "EARLY"),
  monitoring_start_datetime = c("2023-11-03 21:15:00", "2023-11-03 21:15:00", "2023-02-13 01:11:33"),
  monitoring_end_datetime = c("2023-11-06 19:37:00", "2023-11-06 19:37:00", "2024-02-20 20:20:31"),
  analysis_start_date = c("2024-12-19", "2023-11-03", "2022-10-26"),
  analysis_end_date = c("2026-01-23", "2023-11-07", "2024-02-20")
)
day <- function(id, from, to, presence) tibble(analysis_id = id, species = "UNKO", date = seq(as.Date(from), as.Date(to), by = "day"), presence = presence)
detections <- bind_rows(
  day("DESK", "2023-11-04", "2023-11-06", "y"), day("DESK", "2024-12-19", "2026-01-23", "n"),   # analysed a year later
  day("FINE", "2023-11-03", "2023-11-07", "n"),                                                   # one day of slack at the end
  day("EARLY", "2022-10-26", "2023-02-11", "n"), day("EARLY", "2023-02-12", "2023-02-20", "n")  # listed before it was in the water
)
found <- outside_monitoring(deployments, detections)
stopifnot(
  identical(found$analysis_id, c("DESK", "EARLY")),
  identical(found$days, c(401L, 109L)),
  all(found$presence == "n"),                       # the detections inside the deployment are not reported
  found$first[2] == as.Date("2022-10-26"), found$last[2] == as.Date("2023-02-11"),
  nrow(outside_monitoring(deployments, filter(detections, analysis_id == "FINE"))) == 0
)
cat("all right\n")
