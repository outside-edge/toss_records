# The receipt collection reviewed blanks from these source rows before recoding.
source_status <- function(raw) {
  reason <- rep("included", nrow(raw))
  reason[
    !(raw$win_toss == raw$team1_id | raw$win_toss == raw$team2_id)
  ] <- "invalid toss"
  reason[grepl("abandoned|cancelled|walkover", raw$outcome)] <- "abandoned"
  reason[is.na(raw$win_toss)] <- "missing toss"
  reason[grepl("No result", raw$outcome)] <- "no result"
  reason[!raw$bat_or_bowl %in% 1:2] <- "missing choice"
  reason[
    !grepl("Test|First-class|ODI|T20I|Twenty20", raw$type_of_match)
  ] <- "other format"
  reason
}

read_scorecards <- function() {
  x <- read.csv("../fairly_random/data/raw/matches.csv.gz")
  x$id <- as.integer(tools::file_path_sans_ext(basename(x$url)))
  stopifnot(!anyNA(x$id), !anyDuplicated(x$id))
  x$flow <- source_status(x)
  x
}
