options(width = 74)

shortlist <- function(projects, k) {
  scores <- lapply(projects, function(reviews) {
    observed <- reviews[!is.na(reviews)]
    if (length(observed) < 3) return(NULL)
    remaining <- observed[-which.min(observed)]
    remaining <- remaining[-which.max(remaining)]
    mean(remaining)
  })
  eligible <- !vapply(scores, is.null, logical(1))
  ineligible <- names(projects)[!eligible]
  scores <- scores[eligible]
  if (length(scores) > 0) {
    values <- unlist(scores, use.names = FALSE)
    scores <- scores[order(-values, names(scores))]
  }
  selected <- if (k == 0) list() else head(scores, k)
  list(selected = selected, ineligible = ineligible)
}

projects <- list(P03 = c(10, 70, 70, 90), P02 = c(60, 80, 100),
                 P01 = c(70, 70, 70), P04 = c(90, NA))
dput(shortlist(projects, k = 2))
