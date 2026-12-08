options(width = 74)

correct_records <- function(roster, batch) {
  updated <- roster
  decisions <- lapply(batch, function(proposal) "REJECTED")
  for (i in seq_along(batch)) {
    id <- names(batch)[i]
    proposal <- batch[[i]]
    if (is.null(id) || is.na(id) || !id %in% names(roster)) next
    current_marks <- roster[[id]]$marks
    proposed_names <- names(proposal)
    valid_names <- length(proposal) == 0 ||
      (!is.null(proposed_names) && !anyNA(proposed_names) &&
       all(nzchar(proposed_names)) && !anyDuplicated(proposed_names) &&
       all(proposed_names %in% names(current_marks)))
    valid_values <- all(is.finite(proposal)) &&
      all(proposal >= 0 & proposal <= 100)
    if (valid_names && valid_values) {
      new_marks <- current_marks
      if (length(proposal) > 0) new_marks[proposed_names] <- proposal
      updated[[id]]$marks <- new_marks
      decisions[[i]] <- "APPLIED"
    }
  }
  list(records = updated, decisions = decisions)
}

r <- list(A = list(city = "Vellore", marks = c(Q = 40, F = 75)),
          B = list(marks = c(Q = 55, F = 60)))
b <- list(B = c(F = 72, Q = 50), A = c(Q = 80, F = 101),
          X = c(Q = 90))
dput(correct_records(r, b))
