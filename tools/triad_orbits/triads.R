library(ggplot2); library(data.table); library(scales)
M <- fread("triad_totals.csv", colClasses = c(alpha = "character"))
M[, alpha := factor(alpha, levels = c("0.05", "random", "0.95"))]
M[, theta := factor(theta, levels = c("theta 50", "theta 1e6"))]
M[, measure := factor(measure, levels = c("open_cocitation", "open_coupling", "closed_triangle"),
                      labels = c("open co-citation (021D)", "open coupling (021U)", "closed triangles (030T)"))]
L <- rbind(M[, .(measure, alpha, theta, source = "observed", v = observed_median, lo = observed_min, hi = observed_max)],
           M[, .(measure, alpha, theta, source = "null", v = null_median, lo = null_min, hi = null_max)])
L[, source := factor(source, levels = c("observed", "null"))]
p <- ggplot(L, aes(alpha, v, colour = theta, linetype = source, group = interaction(theta, source))) +
  geom_line() + geom_point() + geom_errorbar(aes(ymin = lo, ymax = hi), width = .15, linetype = 1) +
  facet_wrap(~measure, scales = "free_y") + scale_y_log10(labels = label_number(scale_cut = cut_short_scale())) +
  scale_colour_manual(values = c("#d95f02", "#1f78b4")) +
  labs(x = "alpha", y = "number of triads in the network", caption = "Point: median of 3 replicates. Bar: minimum to maximum. Each panel has its own y scale.") +
  theme_bw(base_size = 11) + theme(legend.position = "bottom", panel.grid.minor = element_blank())
for (e in c("png", "pdf", "eps")) ggsave(paste0("triad_totals.", e), p, width = 10, height = 4, dpi = 300, device = e)
ggsave("triad_totals_cairo.eps", p, width = 10, height = 4, device = cairo_ps)
