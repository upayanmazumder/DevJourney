options(width = 74)

reconcile <- function(feeds, tolerance) {
  sensor_order <- unique(unlist(lapply(feeds, names), use.names = FALSE))
  result <- lapply(sensor_order, function(sensor) {
    readings <- unlist(lapply(feeds, function(feed) {
      if (sensor %in% names(feed)) feed[[sensor]] else numeric(0)
    }), use.names = FALSE)
    readings <- readings[is.finite(readings)]
    n <- length(readings)
    if (n == 0) {
      list(n = 0L, estimate = NA_real_, status = "MISSING")
    } else if (n == 1) {
      list(n = 1L, estimate = readings[1], status = "SINGLE")
    } else if (max(readings) - min(readings) <= tolerance) {
      list(n = n, estimate = median(readings), status = "AGREED")
    } else {
      list(n = n, estimate = NA_real_, status = "CONFLICT")
    }
  })
  names(result) <- sensor_order
  result
}

feeds <- list(north = c(T = 20, H = 50, P = NA_real_),
              south = c(H = 58, T = 22, L = 7, P = Inf))
dput(reconcile(feeds, tolerance = 2))
