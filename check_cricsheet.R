source("scorecards.R")
# Cricsheet uses the scorecard number as the file stem.
archive <- commandArgs(trailingOnly = TRUE)
stopifnot(length(archive) == 1, file.exists(archive))
files <- unzip(archive, list = TRUE)$Name
old <- read_scorecards()
new <- read.csv("../fairly_random/data/final_output.csv")
odi <- old[
  old$flow == "included" &
    grepl("ODI", old$type_of_match) &
    old$url %in% new$url,
]
odi$name <- ifelse(odi$win_toss == odi$team1_id, odi$team1, odi$team2)
file <- sub(".html$", ".json", basename(odi$url))
odi <- odi[file %in% files, ]
stopifnot(nrow(odi) > 0, !anyDuplicated(odi$url))
toss <- function(path, archive) {
  con <- unz(archive, path, open = "rb")
  on.exit(close(con))
  info <- jsonlite::fromJSON(con, simplifyVector = FALSE)$info
  stopifnot(info$toss$decision %in% c("bat", "field"))
  c(
    date = info$dates[[1]],
    decision = info$toss$decision,
    winner = info$toss$winner
  )
}
ref <- t(vapply(file[file %in% files], toss, character(3), archive = archive))
choice <- ifelse(ref[, "decision"] == "bat", 1, 2)
stopifnot(as.character(odi$date) == ref[, "date"])
print(table(choice, old$bat_or_bowl[match(odi$url, old$url)]))
print(table(choice, new$bat_or_bowl[match(odi$url, new$url)]))
print(table(sub(" Women$", "", odi$name) == ref[, "winner"]))
