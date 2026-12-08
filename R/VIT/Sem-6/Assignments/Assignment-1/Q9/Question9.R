options(width = 74)

allocate_credits <- function(requests, budget) {
  awarded <- setNames(integer(length(requests)), names(requests))
  remaining <- as.integer(budget)
  priorities <- vapply(requests, function(x) x$priority, numeric(1))
  for (level in sort(unique(priorities))) {
    tier <- which(priorities == level)
    while (remaining > 0 && any(vapply(tier, function(i) {
      awarded[i] < requests[[i]]$need
    }, logical(1)))) {
      for (i in tier) {
        if (remaining == 0) break
        if (awarded[i] < requests[[i]]$need) {
          awarded[i] <- awarded[i] + 1L
          remaining <- remaining - 1L
        }
      }
    }
    if (remaining == 0) break
  }
  teams <- lapply(seq_along(requests), function(i) {
    record <- requests[[i]]
    record$awarded <- unname(awarded[i])
    record
  })
  names(teams) <- names(requests)
  list(teams = teams, remaining = remaining)
}

requests <- list(
  B = list(priority = 2, need = 4), A = list(priority = 1, need = 1),
  C = list(priority = 1, need = 4), D = list(priority = 1, need = 3)
)
dput(allocate_credits(requests, budget = 6))
