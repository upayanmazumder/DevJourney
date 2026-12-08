options(width = 74)

audit_folds <- function(folds) {
  by_fold <- lapply(folds, function(fold) {
    usable <- !is.na(fold$truth) & !is.na(fold$pred)
    truth <- fold$truth[usable]
    pred <- fold$pred[usable]
    tp <- sum(truth == "yes" & pred == "yes")
    fp <- sum(truth == "no" & pred == "yes")
    fn <- sum(truth == "yes" & pred == "no")
    denominator <- 2 * tp + fp + fn
    f1 <- if (denominator == 0) NA_real_ else 2 * tp / denominator
    list(tp = tp, fp = fp, fn = fn, f1 = f1)
  })
  tp <- sum(unlist(lapply(by_fold, `[[`, "tp")))
  fp <- sum(unlist(lapply(by_fold, `[[`, "fp")))
  fn <- sum(unlist(lapply(by_fold, `[[`, "fn")))
  denominator <- 2 * tp + fp + fn
  pooled_f1 <- if (denominator == 0) NA_real_ else 2 * tp / denominator
  list(by_fold = by_fold, pooled_f1 = pooled_f1)
}

folds <- list(
  A = list(truth = c("yes", "no", "yes", NA),
           pred = c("yes", "yes", "no", "yes")),
  B = list(truth = c("yes", "yes"), pred = c("yes", "yes")),
  C = list(truth = "no", pred = "no")
)
dput(audit_folds(folds))
