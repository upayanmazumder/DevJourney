options(width = 74)

choose_cutoff <- function(scores, truth, candidates, cap) {
  usable <- is.finite(scores) & !is.na(truth)
  scores <- scores[usable]
  truth <- truth[usable]
  trials <- lapply(candidates, function(cutoff) {
    predicted <- scores >= cutoff
    list(cutoff = cutoff,
         tp = sum(predicted & truth == 1),
         fp = sum(predicted & truth == 0))
  })
  eligible <- which(vapply(trials, function(x) x$fp <= cap, logical(1)))
  if (length(eligible) == 0) {
    best <- NA_real_
  } else {
    valid <- trials[eligible]
    tp <- vapply(valid, `[[`, numeric(1), "tp")
    fp <- vapply(valid, `[[`, numeric(1), "fp")
    cutoff <- vapply(valid, `[[`, numeric(1), "cutoff")
    best <- cutoff[order(-tp, fp, -cutoff)[1]]
  }
  list(trials = trials, best = as.numeric(best))
}

scores <- c(.9, .8, .7, .6, NA)
truth <- c(1, 0, 1, 0, 1)
candidates <- c(.7, .9, .8, .6)
dput(choose_cutoff(scores, truth, candidates, cap = 1))
