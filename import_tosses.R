# Keep the receipt beside each assignment for offline builds.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 1, dir.exists(args[1]))
path <- "data/records.jsonl"
con <- file(path, "r")
records <- jsonlite::stream_in(con, verbose = FALSE, simplifyVector = FALSE)
close(con)
rows <- lapply(records, function(record) {
  old <- record$original
  value <- function(x) if (is.null(x)) NA_character_ else x
  data.frame(
    id = record$id,
    team1 = record$team1,
    team2 = record$team2,
    date_raw = record$date_raw,
    result = old$result,
    url = old$scorecard,
    status = record$status,
    reason = record$reason,
    winner = value(record$winner),
    choice = value(record$choice),
    source = record$source,
    shield = !is.null(record$evidence$ss),
    receipt = jsonlite::toJSON(record, auto_unbox = TRUE, null = "null") |>
      as.character()
  )
})
review <- do.call(rbind, rows)
stopifnot(
  !anyDuplicated(review$id),
  sum(review$status == "control") == 62,
  sum(review$status != "control") == 1272,
  all(nzchar(review$receipt))
)
attr(review, "source_md5") <- unname(tools::md5sum(path))
saveRDS(review, file.path(args[1], "toss_records.rds"), version = 3)
print(table(review$status))
