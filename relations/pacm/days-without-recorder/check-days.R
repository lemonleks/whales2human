# Days that a table of the map gives for a deployment outside its monitoring dates.
#   Rscript check-days.R public/data/kogia public/data/beaked ...
# Each folder holds deployments.json and detections.csv. Prints one line for each analysis, species and
# answer, and ends with status 1 if there are any "n" (not detected). Reads only, changes nothing.

suppressMessages({
  library(dplyr)
  library(readr)
  library(jsonlite)
})

outside_monitoring <- function(deployments, detections, slack_days = 1) {
  detections |>
    inner_join(
      deployments |>
        select(analysis_id, monitoring_start_datetime, monitoring_end_datetime, analysis_start_date, analysis_end_date),
      by = "analysis_id"
    ) |>
    mutate(
      monitoring_start = as.Date(monitoring_start_datetime),
      monitoring_end = as.Date(monitoring_end_datetime)
    ) |>
    filter(
      presence != "na",
      date < monitoring_start - slack_days | date > monitoring_end + slack_days
    ) |>
    arrange(date) |>
    summarise(
      days = n(), first = first(date), last = last(date),
      .by = c(analysis_id, species, presence, monitoring_start, monitoring_end, analysis_start_date, analysis_end_date)
    ) |>
    arrange(desc(days))
}

if (sys.nframe() == 0) {
  found <- lapply(commandArgs(trailingOnly = TRUE), function(folder) {
    outside_monitoring(
      as_tibble(fromJSON(file.path(folder, "deployments.json"))),
      read_csv(file.path(folder, "detections.csv"), col_types = cols(date = col_date(), .default = col_character()))
    )
  })
  found <- bind_rows(found)
  write_csv(found, stdout())
  quit(status = as.integer(any(found$presence == "n")))
}
