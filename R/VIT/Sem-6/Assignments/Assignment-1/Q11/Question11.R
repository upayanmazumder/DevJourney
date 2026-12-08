options(width = 74)

plan_jobs <- function(deps) {
  completed <- character(0)
  unscheduled <- names(deps)
  rounds <- list()
  while (length(unscheduled) > 0) {
    eligible <- unscheduled[vapply(unscheduled, function(job) {
      all(unique(deps[[job]]) %in% completed)
    }, logical(1))]
    if (length(eligible) == 0) break
    rounds[[length(rounds) + 1L]] <- eligible
    completed <- c(completed, eligible)
    unscheduled <- unscheduled[!unscheduled %in% eligible]
  }
  blocked <- lapply(unscheduled, function(job) {
    prerequisites <- unique(deps[[job]])
    prerequisites[!prerequisites %in% completed]
  })
  names(blocked) <- unscheduled
  list(rounds = rounds, blocked = blocked)
}

deps <- list(
  train = c("clean", "features"), raw = character(0),
  clean = "raw", features = "raw", report = "audit", audit = "report",
  publish = c("train", "audit", "external")
)
dput(plan_jobs(deps))
