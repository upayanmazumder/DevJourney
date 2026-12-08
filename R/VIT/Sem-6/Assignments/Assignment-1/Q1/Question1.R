options(width = 74)

weighted_results <- function(roster, weights) {
  lapply(roster, function(marks) {
    observed <- !is.na(marks)
    if (sum(observed) < 2) {
      return(list(score = NA_real_, status = "INCOMPLETE"))
    }
    used_weights <- weights[names(marks)[observed]]
    raw_score <- sum(marks[observed] * used_weights) / sum(used_weights)
    list(score = round(raw_score, 2),
         status = if (raw_score >= 50) "PASS" else "REVIEW")
  })
}

w <- c(CAT = .3, DA = .2, FAT = .5)
r <- list(
  A = c(FAT = 60, CAT = 40, DA = NA),
  B = c(DA = 60, FAT = 40, CAT = 60),
  C = c(CAT = NA, FAT = 90, DA = NA)
)
dput(weighted_results(r, w))
