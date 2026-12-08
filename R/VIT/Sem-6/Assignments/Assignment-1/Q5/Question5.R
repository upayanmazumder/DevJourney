options(width = 74)

replay <- function(logs) {
  lapply(logs, function(events) {
    state <- "OFF"
    reads <- 0L
    errors <- integer(0)
    for (position in seq_along(events)) {
      event <- events[position]
      if (is.na(event)) {
        errors <- c(errors, as.integer(position))
      } else if (event == "ON" && state == "OFF") {
        state <- "ON"
      } else if (event == "OFF" && state == "ON") {
        state <- "OFF"
      } else if (event == "READ" && state == "ON") {
        reads <- reads + 1L
      } else {
        errors <- c(errors, as.integer(position))
      }
    }
    list(state = state, reads = reads, errors = errors)
  })
}

logs <- list(
  A = c("READ", "ON", "ON", "READ", NA, "OFF", "READ"),
  B = character(0), C = c("ON", "READ")
)
dput(replay(logs))
