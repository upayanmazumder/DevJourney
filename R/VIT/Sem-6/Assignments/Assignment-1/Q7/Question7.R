options(width = 74)

audit_splits <- function(splits) {
  cleaned <- lapply(splits, function(ids) {
    ids <- trimws(ids)
    ids[!is.na(ids) & nzchar(ids)]
  })
  within <- lapply(cleaned, function(ids) {
    ids[!duplicated(ids) & duplicated(ids, fromLast = TRUE)]
  })
  all_ids <- unique(unlist(cleaned, use.names = FALSE))
  across <- lapply(all_ids, function(id) {
    present_in <- names(cleaned)[vapply(cleaned, function(ids) {
      id %in% ids
    }, logical(1))]
    if (length(present_in) >= 2) present_in else NULL
  })
  names(across) <- all_ids
  across <- across[!vapply(across, is.null, logical(1))]
  list(within = within, across = across)
}

splits <- list(train = c(" B", "A", "A", "B", NA),
               valid = c("C", "A "), test = c("C", " ", "A"))
dput(audit_splits(splits))
