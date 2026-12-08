options(width = 74)

longest_alert <- function(series, limit) {
  lapply(series, function(readings) {
    qualifies <- is.finite(readings) & readings > limit
    starts <- which(qualifies & !c(FALSE, head(qualifies, -1)))
    ends <- which(qualifies & !c(tail(qualifies, -1), FALSE))
    if (length(starts) == 0) {
      return(list(start = NA_integer_, end = NA_integer_,
                  length = 0L, peak = NA_real_))
    }
    lengths <- ends - starts + 1L
    peaks <- mapply(function(a, b) max(readings[a:b]), starts, ends)
    winner <- order(-lengths, -peaks, starts)[1]
    list(start = as.integer(starts[winner]),
         end = as.integer(ends[winner]),
         length = as.integer(lengths[winner]),
         peak = as.numeric(peaks[winner]))
  })
}

series <- list(A = c(7, 8, 5, 9, 8, NA, 9, 6),
               B = c(5, Inf, NA))
dput(longest_alert(series, limit = 5))
