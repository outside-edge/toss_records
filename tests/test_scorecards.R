source("scorecards.R")
cards <- data.frame(
  team1_id = 1,
  team2_id = 2,
  win_toss = c(1, NA, 3, NA, NA),
  bat_or_bowl = c(1, 2, 1, 0, 1),
  outcome = c("won", "won", "won", "won", "No result"),
  type_of_match = "ODI"
)
stopifnot(identical(
  source_status(cards),
  c("included", "missing toss", "invalid toss", "missing choice", "no result")
))
